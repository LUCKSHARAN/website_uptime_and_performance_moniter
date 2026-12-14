"""LatencyLens – Website Uptime and Performance Monitor. Python 3.10+, no external dependencies.
Run: python app.py; open http://127.0.0.1:8766
Test: python app.py --test
SQLite is created automatically. Keep the process running for live monitoring.
"""
import os, base64, hmac
import csv, io, json, sqlite3, time, threading, statistics, socket, ssl, ipaddress, http.client, sys, math
from contextlib import contextmanager
from pathlib import Path
from datetime import datetime, timezone, timedelta
from urllib.parse import urlsplit, urljoin, parse_qs
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor
DB = Path(__file__).with_name('monitor.sqlite3')
SITES = [('Google', 'www.google.com'), ('Wikipedia', 'www.wikipedia.org'), ('GitHub', 'github.com'), ('Stack Overflow', 'stackoverflow.com'), ('Microsoft', 'www.microsoft.com'), ('Apple', 'www.apple.com'), ('Amazon', 'www.amazon.com'), ('Reddit', 'www.reddit.com'), ('BBC', 'www.bbc.com'), ('NASA', 'www.nasa.gov'), ('Python', 'www.python.org'), ('W3Schools', 'www.w3schools.com'), ('Cloudflare', 'www.cloudflare.com'), ('Mozilla', 'www.mozilla.org'), ('ISRO', 'www.isro.gov.in')]
CLOUD = 'PORT' in os.environ
ADMIN_USER = os.environ.get('ADMIN_USER', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD', '')
PUBLIC_ORIGIN = os.environ.get('PUBLIC_ORIGIN', os.environ.get('RENDER_EXTERNAL_URL', '')).rstrip('/')
MANUAL_LOCK = threading.Lock()
LAST_MANUAL = 0.0
LOCK = threading.Lock()
STOP = threading.Event()

# Open a connection to the SQLite database.
@contextmanager
def db():
    c = sqlite3.connect(DB, timeout=30)
    try:
        c.row_factory = sqlite3.Row
        c.execute('PRAGMA foreign_keys=ON')
        yield c
        c.commit()
    except BaseException:
        c.rollback()
        raise
    finally:
        c.close()

# Create tables and insert default public websites.
def init():
    with db() as c:
        c.executescript("CREATE TABLE IF NOT EXISTS sites(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,url TEXT NOT NULL,active INTEGER DEFAULT 1,mode TEXT NOT NULL);\nCREATE TABLE IF NOT EXISTS logs(id INTEGER PRIMARY KEY,site INTEGER REFERENCES sites(id) ON DELETE CASCADE,t REAL,ms REAL,code INTEGER,status TEXT,error TEXT,final TEXT);\nCREATE INDEX IF NOT EXISTS logs_site_time ON logs(site,t);\nCREATE TABLE IF NOT EXISTS incidents(id INTEGER PRIMARY KEY,site INTEGER REFERENCES sites(id) ON DELETE CASCADE,start REAL,confirmed REAL,end REAL);\nCREATE TABLE IF NOT EXISTS settings(key TEXT PRIMARY KEY,value INTEGER);\nINSERT OR IGNORE INTO settings VALUES('interval',300),('warning',800),('timeout',10),('confirm',2);\nCREATE TABLE IF NOT EXISTS meta(key TEXT PRIMARY KEY);")
        if not c.execute("SELECT 1 FROM meta WHERE key='seed'").fetchone():
            for name, host in SITES:
                c.execute('INSERT INTO sites(name,url,mode) VALUES(?,?,?)', (name, 'https://' + host, 'live'))
            c.execute("INSERT INTO meta VALUES('seed')")

def settings(c):
    return dict(c.execute('SELECT key,value FROM settings').fetchall())

# Save one check and detect an outage or recovery.
def record(c, s, t, ms, code, status, error, final):
    c.execute('INSERT INTO logs(site,t,ms,code,status,error,final) VALUES(?,?,?,?,?,?,?)', (s, t, ms, code, status, error, final))
    incident = c.execute('SELECT id FROM incidents WHERE site=? AND end IS NULL', (s,)).fetchone()
    if status in ('Operational', 'Degraded') and incident:
        c.execute('UPDATE incidents SET end=? WHERE id=?', (t, incident[0]))
    if status == 'Unavailable' and (not incident):
        n = settings(c)['confirm']
        rows = c.execute('SELECT status,t FROM logs WHERE site=? ORDER BY t DESC,id DESC LIMIT ?', (s, n)).fetchall()
        if len(rows) == n and all((r['status'] == 'Unavailable' for r in rows)):
            c.execute('INSERT INTO incidents(site,start,confirmed) VALUES(?,?,?)', (s, rows[-1]['t'], t))

# Accept only HTTP and HTTPS addresses.
def validate(url):
    p = urlsplit(url)
    if p.scheme not in ('http', 'https') or not p.hostname or p.username or p.password or (p.port not in (None, 80, 443)):
        raise ValueError('Use a public HTTP/HTTPS URL on port 80 or 443')
    return p

# Convert an HTTP response into a readable status.
def classify(code, ms, warning):
    if 200 <= code < 300:
        return 'Degraded' if ms >= warning else 'Operational'
    if code in (401, 403, 429):
        return 'Restricted'
    if code == 404 or code >= 500:
        return 'Unavailable'
    return 'Unknown'

# Measure a real HTTP request. The IP validation protects local network addresses.
def probe(url, config):
    start = time.monotonic()
    final = url
    try:
        for _ in range(6):
            p = validate(final)
            port = p.port or (443 if p.scheme == 'https' else 80)
            addresses = socket.getaddrinfo(p.hostname, port, type=socket.SOCK_STREAM)
            if not addresses or any((not ipaddress.ip_address(a[4][0]).is_global for a in addresses)):
                raise ValueError('Non-public destination blocked')
            ip = addresses[0][4][0]
            timeout = config['timeout']
            conn = http.client.HTTPConnection(p.hostname, port, timeout=timeout)
            raw = socket.create_connection((ip, port), timeout=timeout)
            try:
                conn.sock = ssl.create_default_context().wrap_socket(raw, server_hostname=p.hostname) if p.scheme == 'https' else raw
                conn.request('GET', (p.path or '/') + ('?' + p.query if p.query else ''), headers={'User-Agent': 'CollegeUptimeMonitor/1.0', 'Connection': 'close'})
                res = conn.getresponse()
                code = res.status
                loc = res.getheader('Location')
            finally:
                conn.close()
                raw.close()
            if code in (301, 302, 303, 307, 308) and loc:
                final = urljoin(final, loc)
                continue
            ms = round((time.monotonic() - start) * 1000)
            return (ms, code, classify(code, ms, config['warning']), '', final)
        return (None, None, 'Unknown', 'Too many redirects', final)
    except ValueError as e:
        return (None, None, 'Unknown', str(e), final)
    except (OSError, http.client.HTTPException) as e:
        return (None, None, 'Unavailable', str(e), final)

# Run checks in a small worker pool to avoid blocking the dashboard.
def check(site=None, manual=False):
    if not LOCK.acquire(blocking=manual):
        return False
    try:
        with db() as c:
            cfg = settings(c)
            rows = c.execute("SELECT * FROM sites WHERE mode='live' AND active=1" + (' AND id=?' if site else ''), (site,) if site else ()).fetchall()
            rows = [r for r in rows if manual or time.time() - (c.execute('SELECT MAX(t) FROM logs WHERE site=?', (r['id'],)).fetchone()[0] or 0) >= (30 if site else cfg['interval'])]
        with ThreadPoolExecutor(max_workers=4) as pool:
            results = list(pool.map(lambda r: probe(r['url'], cfg), rows))
        with db() as c:
            for r, result in zip(rows, results):
                if c.execute('SELECT 1 FROM sites WHERE id=? AND url=? AND active=1', (r['id'], r['url'])).fetchone():
                    record(c, r['id'], time.time(), *result)
        return len(rows)
    finally:
        LOCK.release()

# Keep checking websites while the Python server is running.
def scheduler():
    while not STOP.is_set():
        try:
            check()
        except Exception as e:
            print('Monitoring error:', e)
        STOP.wait(15)

# Calculate uptime, average latency and health score from saved checks.
def metrics(rows):
    good = [r for r in rows if r['status'] in ('Operational', 'Degraded')]
    bad = sum((r['status'] == 'Unavailable' for r in rows))
    vals = sorted((r['ms'] for r in good if r['ms'] is not None))
    eligible = len(good) + bad
    uptime = 100 * len(good) / eligible if eligible else None
    avg = statistics.mean(vals) if vals else None
    sd = statistics.pstdev(vals) if vals else None
    score = round(0.5 * uptime + 0.25 * max(0, 100 - (avg or 2000) / 20) + 0.15 * max(0, 100 - (sd or 0) / 10) + 0.1 * uptime) if eligible >= 5 and vals else None
    return dict(total=len(rows), good=len(good), fail=bad, unknown=len(rows) - eligible, uptime=uptime, avg=avg, median=statistics.median(vals) if vals else None, p95=vals[math.ceil(0.95 * len(vals)) - 1] if vals else None, minimum=min(vals) if vals else None, maximum=max(vals) if vals else None, sd=sd, score=score)

# Prepare the dashboard data for the browser.
def data(mode, hours):
    now = time.time()
    since = now - hours * 3600 if hours else 0
    with db() as c:
        sites = []
        allrows = []
        for s in c.execute('SELECT * FROM sites WHERE mode=?', (mode,)).fetchall():
            rows = [dict(r) for r in c.execute('SELECT * FROM logs WHERE site=? AND t>=? ORDER BY t,id', (s['id'], since))]
            latest = c.execute('SELECT * FROM logs WHERE site=? ORDER BY t DESC,id DESC LIMIT 1', (s['id'],)).fetchone()
            allrows += rows
            sites.append(dict(s, **metrics(rows), latest=dict(latest) if latest else None, history=rows[-48:]))
        incidents = [dict(r) for r in c.execute('SELECT incidents.*,sites.name FROM incidents JOIN sites ON sites.id=incidents.site WHERE mode=? AND (end IS NULL OR end>=?) ORDER BY start DESC', (mode, since))]
        heat = {}
        trend = {}
        codes = {}
        for r in allrows:
            key = str(r['code'] or 'No response')
            codes[key] = codes.get(key, 0) + 1
            if r['ms'] is None or r['status'] not in ('Operational', 'Degraded'):
                continue
            dt = datetime.fromtimestamp(r['t'], timezone(timedelta(hours=5, minutes=30)))
            key = f'{dt.weekday()}-{dt.hour}'
            heat.setdefault(key, []).append(r['ms'])
            trend.setdefault(dt.strftime('%m-%d %H:00'), []).append(r['ms'])
        return dict(sites=sites, summary=metrics(allrows), incidents=incidents, heat={k: [round(statistics.mean(v)), len(v)] for k, v in heat.items()}, trend=[[k, round(statistics.mean(v))] for k, v in sorted(trend.items())], codes=codes, settings=settings(c), busy=LOCK.locked(), stored=c.execute("SELECT COUNT(*) FROM logs").fetchone()[0])
FRONTEND = Path(__file__).resolve().parent / 'frontend'

class Handler(BaseHTTPRequestHandler):

    def authorized(self):
        if not CLOUD:
            return True
        expected = 'Basic ' + base64.b64encode((ADMIN_USER + ':' + ADMIN_PASSWORD).encode()).decode()
        supplied = self.headers.get('Authorization', '')
        if hmac.compare_digest(supplied.encode(), expected.encode()):
            return True
        self.send_response(401)
        self.send_header('WWW-Authenticate', 'Basic realm="LatencyLens"')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', '0')
        self.end_headers()
        return False


    def send(self, body, kind='application/json', code=200, filename=None):
        if isinstance(body, str):
            body = body.encode()
        self.send_response(code)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        if filename:
            self.send_header('Content-Disposition', 'attachment; filename=' + filename)
        self.end_headers()
        self.wfile.write(body)

    def j(self, obj, code=200):
        self.send(json.dumps(obj), 'application/json', code)

    def do_GET(self):
        if self.path == "/api/health":
            self.j({"status": "ok"})
            return
        if not self.authorized():
            return
        try:
            p = urlsplit(self.path)
            q = parse_qs(p.query)
            mode = q.get('mode', ['live'])[0]
            hours = int(q.get('hours', ['168'])[0])
            assert mode == 'live' and 0 <= hours <= 720
            assets = {'/': ('index.html', 'text/html'), '/frontend/styles.css': ('styles.css', 'text/css'), '/frontend/app.js': ('app.js', 'application/javascript')}
            if p.path in assets:
                filename, kind = assets[p.path]
                self.send((FRONTEND / filename).read_bytes(), kind + '; charset=utf-8')
                return
            if p.path == '/api/health':
                self.j({'status': 'ok'})
                return
            if p.path == '/api/history':
                sid = int(q.get('id', ['0'])[0])
                since = float(q.get('from', ['0'])[0])
                until = float(q.get('to', [str(time.time()+1)])[0])
                with db() as c:
                    rows = [dict(r) for r in c.execute("SELECT logs.*,sites.name,sites.url FROM logs JOIN sites ON sites.id=logs.site WHERE (?=0 OR site=?) AND t>=? AND t<=? ORDER BY t DESC,logs.id DESC", (sid,sid,since,until))]
                if q.get('format') == ['csv']:
                    out = io.StringIO(); w = csv.writer(out)
                    keys = ['name','url','t','ms','code','status','error','final']
                    w.writerow(['Website','URL','Checked at IST','Response ms','HTTP','Status','Error','Final URL'])
                    for r in rows:
                        r['t'] = datetime.fromtimestamp(r['t'], timezone(timedelta(hours=5,minutes=30))).isoformat()
                        w.writerow(["'"+v if isinstance(v,str) and v.startswith(('=','+','-','@')) else v for v in (r[k] for k in keys)])
                    self.send(out.getvalue(), 'text/csv', filename='monitoring_history.csv')
                else:
                    self.j(rows)
                return
            if p.path not in ('/api/data', '/api/export'):
                self.j({'error': 'Not found'}, 404)
                return
            d = data(mode, hours)
            if p.path == '/api/data':
                self.j(d)
                return
            if q.get('format', ['csv'])[0] == 'json':
                self.send(json.dumps(d, indent=2), 'application/json', filename=mode + '_report.json')
                return
            out = io.StringIO()
            w = csv.writer(out)
            w.writerow(['mode', 'website', 'url', 'checks', 'uptime_percent', 'average_ms', 'failures', 'health_score'])
            for s in d['sites']:
                w.writerow([mode, *["'" + v if isinstance(v, str) and v.startswith(('=', '+', '-', '@')) else v for v in [s[k] for k in ('name', 'url', 'total', 'uptime', 'avg', 'fail', 'score')]]])
            self.send(out.getvalue(), 'text/csv', filename=mode + '_report.csv')
        except Exception as e:
            self.j({'error': str(e) or 'Invalid request'}, 400)

    def do_POST(self):
        global LAST_MANUAL
        if not self.authorized():
            return
        try:
            if self.path != '/api/action':
                self.j({'error': 'Not found'}, 404)
                return
            if self.headers.get('Origin') not in ((PUBLIC_ORIGIN,) if CLOUD else (None, 'http://127.0.0.1:8765', 'http://localhost:8765', 'http://127.0.0.1:8766', 'http://localhost:8766')):
                raise ValueError('Invalid origin')
            n = int(self.headers.get('Content-Length', '0'))
            assert 0 < n <= 10000
            j = json.loads(self.rfile.read(n))
            a = j['action']
            mode = j.get('mode', 'live')
            assert mode == 'live'
            sid = j.get('id')
            if a == 'check':
                if CLOUD:
                    with MANUAL_LOCK:
                        now = time.monotonic()
                        if LOCK.locked() or (LAST_MANUAL and now - LAST_MANUAL < 10):
                            self.j({'error': 'Monitoring busy or rate limited; try again shortly'}, 429)
                            return
                        LAST_MANUAL = now
                count = check(sid, manual=True)
                self.j({'ok': True, 'count': count})
                return
            with db() as c:
                s = c.execute('SELECT * FROM sites WHERE id=? AND mode=?', (sid, mode)).fetchone() if sid else None
                if sid and (not s):
                    raise ValueError('Website not found')
                if a in ('add', 'edit'):
                    name = j['name'].strip()
                    url = j['url'].strip()
                    validate(url)
                    assert 0 < len(name) <= 100 and len(url) <= 2000
                    if a == 'add':
                        c.execute('INSERT INTO sites(name,url,mode) VALUES(?,?,?)', (name, url, mode))
                    elif s:
                        if s['url'] != url:
                            c.execute("UPDATE sites SET active=0,mode='archived' WHERE id=?", (sid,))
                            c.execute('INSERT INTO sites(name,url,mode,active) VALUES(?,?,?,?)', (name,url,mode,s['active']))
                        else:
                            c.execute('UPDATE sites SET name=? WHERE id=?', (name,sid))
                elif a == 'toggle' and s:
                    c.execute('UPDATE sites SET active=1-active WHERE id=?', (sid,))
                elif a == 'delete' and s:
                    c.execute("UPDATE sites SET active=0,mode='archived' WHERE id=?", (sid,))
                elif a == 'settings':
                    for k, (lo, hi) in {'interval': (60, 86400), 'warning': (100, 10000), 'timeout': (1, 30), 'confirm': (2, 10)}.items():
                        v = j['values'][k]
                        assert type(v) == int and lo <= v <= hi
                        c.execute('UPDATE settings SET value=? WHERE key=?', (v, k))
                elif a == 'check' and mode == 'live':
                    threading.Thread(target=check, args=(sid,), daemon=True).start()
                else:
                    raise ValueError('Invalid action or mode')
            self.j({'ok': True})
        except Exception as e:
            self.j({'error': str(e) or 'Invalid input'}, 400)

    def log_message(self, *args):
        pass

# Use a temporary database so tests never change your real history.
def selftest():
    global DB
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        DB = Path(t) / 'test.sqlite'
        init()
        assert len(data('live', 168)['sites']) == 15
        assert not data('demo', 168)['sites']
        assert data('live', 168)['summary']['total'] == 0
        assert classify(403, 10, 800) == 'Restricted'
        assert classify(200, 900, 800) == 'Degraded'
        assert classify(500, 10, 800) == 'Unavailable'
        assert probe('http://127.0.0.1', {'timeout': 1, 'warning': 800})[2] == 'Unknown'
        with db() as c:
            sid = c.execute("SELECT id FROM sites WHERE mode='live' LIMIT 1").fetchone()[0]
            now = time.time()
            record(c, sid, now - 2, None, 500, 'Unavailable', '', '')
            record(c, sid, now - 1, None, 500, 'Unavailable', '', '')
            assert c.execute('SELECT end FROM incidents WHERE site=?', (sid,)).fetchone()[0] is None
            record(c, sid, now, 100, 200, 'Operational', '', '')
            assert c.execute('SELECT end FROM incidents WHERE site=?', (sid,)).fetchone()[0] is not None
        assert data('live', 24)['summary']['fail'] == 2
        assert round(data('live', 24)['summary']['uptime'], 2) == 33.33
        print('Self-tests passed: live initialization, no sample records, classification, private IP blocking, incident recovery, uptime.')
if __name__ == '__main__':
    if '--test' in sys.argv:
        selftest()
    else:
        if CLOUD and (len(ADMIN_PASSWORD) < 12 or not PUBLIC_ORIGIN.startswith('https://')):
            raise SystemExit('Set ADMIN_PASSWORD (at least 12 characters) and PUBLIC_ORIGIN or RENDER_EXTERNAL_URL (HTTPS).')
        init()
        port = int(os.environ.get('PORT', '8766'))
        host = '0.0.0.0' if CLOUD else '127.0.0.1'
        server = ThreadingHTTPServer((host, port), Handler)
        threading.Thread(target=scheduler, daemon=True).start()
        print(f'LatencyLens server running on {host}:{port}', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            STOP.set()
            server.server_close()

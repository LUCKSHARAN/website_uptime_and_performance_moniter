# Website Uptime and Performance Monitor

A web-based monitoring application designed to track website availability, HTTP status codes, response time, uptime, downtime and historical performance through a centralized interactive dashboard.

This project was developed as an academic micro-project at Alliance School of Advanced Computing, Alliance University.

## Live Website

**Cloud Deployment:** [Website Uptime and Performance Monitor](https://website-uptime-and-performance-moniter.onrender.com/)

The application is successfully deployed on Render using its free web service.

Administrator authentication is required to access the hosted dashboard. The free instance may take approximately 50 seconds or more to start after a period of inactivity.

## Project Objectives

- Monitor the availability of multiple public websites.
- Measure website response time in milliseconds.
- Record HTTP status codes and connection failures.
- Calculate website uptime and identify downtime incidents.
- Analyse historical website performance.
- Provide interactive graphs and website comparisons.
- Generate downloadable monitoring reports.

## Key Features

- Real-time website availability monitoring.
- 15 predefined public websites.
- Add and manage custom website URLs.
- Automatic and manual website checks.
- HTTP and HTTPS request monitoring.
- UP, DOWN, Degraded and Restricted status classification.
- Response-time graphs and performance analytics.
- Downtime detection and recovery history.
- Website performance comparison.
- Persistent local monitoring history.
- Date-based filtering and CSV export.
- PDF reports through browser print-to-PDF.
- Responsive dashboard with theme support.
- Administrator authentication for cloud access.
- Configurable monitoring intervals and response-time thresholds.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python |
| Web Server | Python HTTP Server |
| Website Monitoring | HTTP/HTTPS using Python http.client |
| Database | SQLite |
| Data Visualization | JavaScript, SVG and CSS |
| Cloud Hosting | Render |
| Version Control | Git and GitHub |
| Development Environment | Visual Studio Code |

## System Architecture

The application follows a three-tier architecture.

### Presentation Layer

The frontend dashboard is developed using HTML, CSS and JavaScript. It allows users to manage websites, initiate monitoring checks, view performance graphs and generate reports.

### Application Layer

The Python backend handles HTTP API requests, website monitoring, automatic scheduling, response-time measurement, status classification and analytical calculations.

### Data Layer

SQLite stores website URLs, monitoring records, timestamps, response times, HTTP status codes, downtime incidents and application settings.

The monitoring engine communicates with external websites through HTTP and HTTPS requests and stores the collected results in the database.

## Project Structure

```text
website_uptime_and_performance_moniter/
│
├── app.py
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
│
├── monitor.sqlite3
├── requirements.txt
├── README.md
├── STUDENT_GUIDE.md
├── TEST_RESULTS.txt
├── start.bat
├── start.sh
└── .gitignore
```

The SQLite database is automatically created when the application starts if it does not already exist.

## Installation and Local Execution

### Prerequisites

- Python 3.10 or newer
- Git
- Web browser
- Active internet connection
- Visual Studio Code (optional)

No third-party Python packages are required.

### Step 1: Clone the Repository

```bash
git clone https://github.com/LUCKSHARAN/website_uptime_and_performance_moniter.git
```

### Step 2: Open the Project Directory

```bash
cd website_uptime_and_performance_moniter
```

### Step 3: Start the Application

```bash
python app.py
```

On Windows, the following command can also be used:

```bash
py app.py
```

On macOS or Linux:

```bash
python3 app.py
```

Windows users can alternatively double-click `start.bat`.

### Step 4: Access the Dashboard

Open the following URL in a web browser:

http://127.0.0.1:8766

To stop the local server, press `Ctrl+C` in the terminal.

## Application Modules

| Module | Description |
|---|---|
| Website Status | Displays current availability and response time |
| Performance | Displays response-time graphs and performance statistics |
| Downtime History | Records website failures and recovery incidents |
| Compare Websites | Compares website availability and response performance |
| Manage Websites | Adds, edits and removes monitored websites |
| History | Displays previously recorded monitoring results |
| Reports | Generates monitoring summaries and downloadable reports |
| Settings | Configures monitoring intervals and thresholds |
| How It Works | Explains the monitoring process and calculations |

## Monitoring Process

1. The user selects or adds a website URL.
2. The Python monitoring engine sends an HTTP or HTTPS request.
3. The system measures the response time and records the HTTP status code.
4. The website is classified according to its response and availability.
5. The monitoring result is saved in the SQLite database.
6. The dashboard displays updated results, graphs and statistics.
7. Automatic monitoring repeats at the configured interval while the backend is running.

## Performance Metrics

### Response Time

The time taken to receive a website response, measured in milliseconds.

```text
Response Time (ms) = (End Time - Start Time) × 1000
```

This represents HTTP request response time rather than complete browser page-loading time.

### Uptime Percentage

The percentage of eligible monitoring checks in which a website was available.

```text
Uptime (%) = (Successful Checks / Eligible Checks) × 100
```

Restricted or unknown results are handled separately where applicable.

### Downtime

The observed period during which a website is unavailable, based on recorded failure and recovery timestamps.

### Average Response Time

The average response time of successful monitoring measurements.

## Data Collection and Storage

The project generates its own real-time monitoring dataset rather than using an existing external dataset.

Each monitoring record contains information such as:

- Website URL
- HTTP status code
- Response time
- Availability status
- Monitoring timestamp
- Error details, when applicable

All local monitoring records are stored in `monitor.sqlite3`.

The database retains saved records when the local application is stopped and restarted. Monitoring history can be filtered by date and exported in CSV format.

Removing a website or changing its URL archives its previous monitoring history.

Automatic monitoring collects data only while the backend is running. No artificial monitoring records are generated during offline periods.

## Cloud Deployment

The application is deployed on Render and supports both local and cloud execution.

**Hosting Platform:** Render

**Instance Type:** Free

**Database:** SQLite

**Live URL:**

https://website-uptime-and-performance-moniter.onrender.com/

### Render Configuration

| Setting | Value |
|---|---|
| Runtime | Python |
| Branch | main |
| Build Command | pip install -r requirements.txt |
| Start Command | python app.py |
| Host | 0.0.0.0 |
| Port | Automatically assigned by Render |
| Health Check Path | /api/health |

### Environment Variables

| Variable | Description |
|---|---|
| ADMIN_USER | Administrator username |
| ADMIN_PASSWORD | Private administrator password of at least 12 characters |
| PUBLIC_ORIGIN | HTTPS URL of the deployed application |
| PORT | Automatically provided by Render |

Administrator credentials must be configured privately through the Render dashboard and must not be committed to GitHub.

### Cloud Hosting Limitations

- The free Render instance may sleep after approximately 15 minutes without incoming traffic.
- Opening the hosted website automatically wakes the service.
- Automatic monitoring stops while the instance is sleeping or suspended.
- SQLite data on the free cloud instance may be lost during restarts or redeployments.
- The local SQLite database should be maintained as a backup for long-term monitoring.
- The application is designed for educational demonstration and is not a fully hardened production monitoring service.

## Testing

Run the built-in automated tests using:

```bash
python app.py --test
```

The self-tests cover:

- Database initialization.
- Verification that no sample monitoring records are generated.
- Website status classification.
- Private IP address blocking.
- Downtime incident recovery.
- Uptime percentage calculation.

The automated tests do not verify every browser interaction or external website connectivity.

## Reports and Data Export

The application supports:

- Website availability reports.
- Average response-time analysis.
- Downtime incident reports.
- Website performance comparisons.
- Historical monitoring records.
- CSV data export.
- PDF reports using browser print-to-PDF.

## Project Limitations

- Monitoring requires an active internet connection.
- External websites may block automated HTTP requests.
- Response times depend on network conditions and server location.
- HTTP response time does not represent complete webpage loading time.
- Continuous monitoring requires the backend to remain active.
- A complete seven-day monitoring dataset requires seven days of actual data collection.

## Future Enhancements

- Email and SMS downtime notifications.
- Permanent cloud database integration.
- Continuous 24/7 cloud monitoring.
- Individual monitoring intervals for each website.
- Advanced performance trend analysis.
- SSL certificate expiry monitoring.
- Monitoring from multiple geographical locations.
- Enhanced authentication and user management.
- Automated scheduled reports.

## References

- [Python Documentation](https://docs.python.org/3/)
- [Python HTTP Server](https://docs.python.org/3/library/http.server.html)
- [Python HTTP Client](https://docs.python.org/3/library/http.client.html)
- [SQLite Documentation](https://www.sqlite.org/docs.html)
- [HTTP Status Codes](https://developer.mozilla.org/en-US/docs/Web/HTTP/Status)
- [Render Documentation](https://render.com/docs)
- [GitHub Documentation](https://docs.github.com/)

## Developer Details

| Particular | Details |
|---|---|
| Student Name | Lucksharan K |
| Registration Number | 2023LIFT07AED068 |
| Programme | B.Tech – Information Technology |
| Institution | Alliance University |
| School | Alliance School of Advanced Computing |
| Faculty Supervisor | Mr. Sudhir Chaudhary |
| Academic Year | 2026–2027 |
| Project Type | Academic Micro-Project |

## Project Links

**GitHub Repository:**

https://github.com/LUCKSHARAN/website_uptime_and_performance_moniter

**Live Cloud Application:**git status

https://website-uptime-and-performance-moniter.onrender.com/

---

Developed as an academic micro-project demonstrating the practical application of computer networks, database management, web development and cloud computing.
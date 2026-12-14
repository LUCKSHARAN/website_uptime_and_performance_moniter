# LatencyLens – Website Uptime and Performance Monitor

A lightweight web-based monitoring application that tracks website availability, HTTP status codes, response time, uptime, downtime and historical performance through an interactive dashboard.

## Live Demo

[Launch LatencyLens](https://website-uptime-and-performance-moniter.onrender.com/)

The application is deployed on Render. Administrator authentication is required to access the hosted dashboard.

The free cloud instance may take 50 seconds or more to start after inactivity.

## Features

- Real-time website availability monitoring.
- 15 predefined public websites.
- Add, edit and remove custom website URLs.
- Automatic and manual monitoring.
- HTTP and HTTPS status checking.
- Response-time measurement in milliseconds.
- UP, DOWN, Degraded and Restricted status classification.
- Interactive performance graphs.
- Uptime and downtime analysis.
- Website performance comparison.
- Persistent local monitoring history.
- Date-based filtering.
- CSV export and PDF reports.
- Configurable monitoring intervals and thresholds.
- Responsive dashboard with theme support.
- Password-protected cloud access.

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python |
| Web Server | Python HTTP Server |
| Monitoring | Python http.client |
| Database | SQLite |
| Data Visualization | JavaScript, SVG and CSS |
| Cloud Hosting | Render |
| Version Control | Git and GitHub |

## System Architecture

The application follows a three-tier architecture:

- **Presentation Layer:** Interactive frontend dashboard developed using HTML, CSS and JavaScript.
- **Application Layer:** Python backend responsible for monitoring, scheduling, API requests and analytical calculations.
- **Data Layer:** SQLite database responsible for storing website details, monitoring history, incidents and application settings.

The monitoring engine communicates with external websites using HTTP/HTTPS requests, processes the responses and stores the collected measurements in the database.

## Project Structure

```text
website_uptime_and_performance_moniter/
├── app.py
├── frontend/
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── monitor.sqlite3
├── requirements.txt
├── README.md
├── STUDENT_GUIDE.md
├── TEST_RESULTS.txt
├── start.bat
├── start.sh
└── .gitignore
```

The `monitor.sqlite3` database is automatically generated when the application starts.

## Installation and Setup

### Prerequisites

- Python 3.10 or newer
- Git
- Web browser
- Active internet connection

No third-party Python packages are required.

### Clone the Repository

```bash
git clone https://github.com/LUCKSHARAN/website_uptime_and_performance_moniter.git
cd website_uptime_and_performance_moniter
```

### Run the Application

```bash
python app.py
```

For Windows:

```bash
py app.py
```

For macOS or Linux:

```bash
python3 app.py
```

Windows users can also double-click `start.bat`.

### Access the Application

Open the following URL in a web browser:

http://127.0.0.1:8766

Press `Ctrl+C` in the terminal to stop the local server.

## Application Modules

| Module | Description |
|---|---|
| Website Status | Displays current website availability and response time |
| Performance | Displays performance graphs and response-time statistics |
| Downtime History | Tracks website failures and recovery incidents |
| Compare Websites | Compares availability and response performance |
| Manage Websites | Adds, edits and removes monitored websites |
| History | Displays historical monitoring records with filters |
| Reports | Generates summaries and downloadable reports |
| Settings | Configures monitoring intervals and thresholds |
| How It Works | Explains monitoring functionality and calculations |

## How It Works

1. A website URL is selected or added through the dashboard.
2. The Python backend sends an HTTP or HTTPS request.
3. The monitoring engine records the response time and HTTP status code.
4. The website is classified according to its availability and performance.
5. Monitoring results are stored in the SQLite database.
6. The dashboard displays updated statistics and graphs.
7. Automatic monitoring repeats at the configured interval while the backend is running.

## Monitoring Metrics

### Response Time

Measures the time taken to receive a website response.

```text
Response Time (ms) = (End Time - Start Time) × 1000
```

### Uptime Percentage

Calculates website availability based on eligible monitoring checks.

```text
Uptime (%) = (Successful Checks / Eligible Checks) × 100
```

### Downtime

Measures the observed period between website failure and recovery.

### Average Response Time

Calculates the average response time of successful monitoring measurements.

### HTTP Status Codes

Records HTTP response codes to help identify successful requests, redirects, client errors and server errors.

## Data Collection

The application generates its own real-time monitoring dataset through actual HTTP/HTTPS requests.

Each monitoring record contains:

- Website URL
- Monitoring timestamp
- HTTP status code
- Response time
- Availability status
- Error information, when applicable

No artificial monitoring records are generated.

## Database and Persistent History

SQLite is used to store website details, monitoring results, downtime incidents and application settings.

- Local monitoring records remain available after restarting the application.
- Historical records can be filtered by date.
- Monitoring records can be exported in CSV format.
- Removing a website or changing its URL archives its previous monitoring history.
- Automatic monitoring operates only while the backend is running.

Keep `monitor.sqlite3` beside `app.py` and back up the database before replacing project files.

## Cloud Deployment

The application supports local execution and cloud deployment through Render.

**Live Application:**

https://website-uptime-and-performance-moniter.onrender.com/

### Render Configuration

| Setting | Value |
|---|---|
| Hosting Platform | Render |
| Instance Type | Free |
| Runtime | Python |
| Branch | main |
| Build Command | pip install -r requirements.txt |
| Start Command | python app.py |
| Host | 0.0.0.0 |
| Port | Automatically assigned |
| Health Check Path | /api/health |
| Database | SQLite |

### Environment Variables

| Variable | Purpose |
|---|---|
| ADMIN_USER | Administrator username |
| ADMIN_PASSWORD | Administrator password, minimum 12 characters |
| PUBLIC_ORIGIN | Deployed application HTTPS URL |
| PORT | Automatically provided by Render |

Administrator credentials must be configured privately through the hosting platform and must not be committed to the repository.

### Cloud Hosting Limitations

- The free Render instance may sleep after approximately 15 minutes of inactivity.
- Accessing the application automatically wakes the service.
- Monitoring stops while the cloud instance is sleeping or suspended.
- SQLite data on the free cloud instance may be lost during restarts or redeployments.
- Permanent cloud storage is not currently configured.

## Reports and Export

The application provides:

- Website availability reports.
- Response-time analysis.
- Uptime and downtime summaries.
- Website performance comparisons.
- Historical monitoring records.
- CSV data export.
- PDF reports through browser print-to-PDF.

## Testing

Run the built-in automated self-tests:

```bash
python app.py --test
```

The tests cover:

- Database initialization.
- Absence of artificial monitoring records.
- Website status classification.
- Private IP address blocking.
- Downtime incident recovery.
- Uptime calculation.

Automated tests do not verify every browser interaction or external website connection.



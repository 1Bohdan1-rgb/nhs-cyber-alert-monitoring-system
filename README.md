# NHS Cyber Alert Monitoring System (Educational v2)

This is an educational Python project that simulates a simple cyber alert monitoring system for a small Linux environment (e.g. a test NHS-style server or lab machine).

The script performs three main types of checks:

1. Host connectivity checks (ICMP ping)
2. Suspicious local port checks
3. Log file keyword scanning

All detected events are:

- logged to a log file using the Python logging module,
- printed in colour in the terminal,
- collected into an in-memory list and sent as an HTML summary email with a table of all events.

> ⚠️ This project is for learning and demonstration only.  
> It is not an official NHS tool and must not be used in production environments without proper review and hardening.

---

## Features

- ✅ Ping multiple hosts (e.g. 8.8.8.8, 1.1.1.1, `localhost`)
- ✅ Check suspicious local ports (e.g. 23, `3389`)
- ✅ Scan one or more log files for critical keywords (e.g. alert, failed, critical, `error`)
- ✅ Colourised console output for WARNING / CRITICAL events
- ✅ Per-event logging to nhs_cyber_alert.log
- ✅ One HTML summary report email with:
  - headline banner,
  - total alert statistics,
  - breakdown by source (HOST / PORT / LOG),
  - table with all events (time, severity, source, message).

---

## Requirements

- Linux environment (tested on Ubuntu 22.04 in VirtualBox)
- Python 3.8+
- Internet access for outbound email (SMTP)

The script uses only Python standard library modules:

- logging, os, socket, subprocess, datetime, time
- smtplib, ssl
- email.mime.text for HTML email

No external pip packages are required.

---

## Configuration

At the top of nhs_cyber_alert.py you will find several configuration constants, for example:

- HOSTS_TO_PING – list of hosts to check with ICMP ping  
- SUSPICIOUS_PORTS – list of local TCP ports to test  
- LOG_FILES_TO_SCAN – list of log file paths  
- LOG_KEYWORDS – list of keywords to search in log files  

Email settings:

- EMAIL_ENABLED – True / False
- SMTP_SERVER, SMTP_PORT
- SMTP_USERNAME, SMTP_PASSWORD
- EMAIL_FROM, EMAIL_TO

> ⚠️ Do not commit real passwords or sensitive data to a public repository.  
> For a public demo, use fake SMTP credentials or environment variables.

---

## How it works (overview)

1. Host checks

   ```python
   check_hosts()
• Pings each host from HOSTS_TO_PING.
 • If host is reachable → [INFO] Host reachable: ...
 • If not → log_alert("Host NOT reachable: ...", severity="WARNING", source="HOST")
2. Port checks
check_suspicious_ports()
• Tries to connect to 127.0.0.1 on each port in SUSPICIOUS_PORTS.
 • If connect succeeds → CRITICAL alert (port open).
 • If fails → [INFO] Suspicious port closed (OK).
3. Log file scan
scan_log_files()
 • For each path in LOG_FILES_TO_SCAN:
 • If file not found → logging.warning(...)
 • If found → read content and search for keywords.
 • On match → CRITICAL alert with source="LOG".
4. Summary email
At the end of the scan:
send_summary_email()
 • Builds HTML with:
 • total number of alerts,
 • how many CRITICAL and WARNING,
 • how many alerts came from HOST / PORT / LOG,
 • a <table> listing each event.
 • Sends it via SMTP as one HTML email with subject
“NHS Cyber Alert – Summary Report”.
Usage

Run a single scan:
python3 nhs_cyber_alert.py
Run in loop mode (periodic monitoring):

python3 nhs_cyber_alert.py --loop
In loop mode the script:
 • runs all checks,
 • sends summary email (if there were events),
 • sleeps for LOOP_INTERVAL seconds,
 • repeats.
Example output

Console (simplified):

[INFO] === NHS Cyber Alert Scan START ===
[INFO] Starting host connectivity checks...
[INFO] Host reachable: 8.8.8.8
[INFO] Host reachable: 1.1.1.1
[INFO] Host reachable: localhost
[INFO] Starting suspicious port checks...
[INFO] Suspicious port closed (OK): 23
[INFO] Suspicious port closed (OK): 3389
[INFO] Starting log file scan...
[CRITICAL] Keyword 'ALERT' found in log file nhs_cyber_alert.log
[CRITICAL] Keyword 'failed' found in log file nhs_cyber_alert.log
[CRITICAL] Keyword 'critical' found in log file nhs_cyber_alert.log
[CRITICAL] Keyword 'error' found in log file nhs_cyber_alert.log
[INFO] === NHS Cyber Alert Scan END ===
[SUMMARY EMAIL SENT]
Email:
 • Banner: “NHS Cyber Alert Monitoring System”
 • Section with total number of alerts and per-source statistics
 • HTML table of all events.

Disclaimer

This is an educational project only:
 • not affiliated with the real NHS;
 • not audited for security;
 • not intended for real clinical or production use.

Use it to demonstrate:
 • Python scripting,
 • basic network checks,
 • log monitoring,
 • email alerting,
 • working with Linux and automation.


#!/usr/bin/env python3
"""
NHS Cyber Alert Monitoring System (Educational v2)
Author: Bohdan Zvarych
Features:
  - Pings key hosts
  - Checks local suspicious ports
  - Scans log files for risky keywords
  - Colour output in terminal
  - Logs to file
  - Optional email alerts for CRITICAL events (configurable in config.json)
"""

import subprocess
import socket
import time
import logging
import argparse
from datetime import datetime
import platform
import json
import os
from pathlib import Path
import smtplib
from email.message import EmailMessage

# Зібрані події поточного скану
ALERT_EVENTS = []

# =========================
# CONFIG
# =========================

CONFIG_FILE = "config.json"

DEFAULT_CONFIG = {
    "log_file": "nhs_cyber_alert.log",
    "hosts_to_ping": ["8.8.8.8", "1.1.1.1", "localhost"],
    "suspicious_ports": [23, 3389],
    "loop_interval": 600,
    "log_files_to_scan": ["nhs_cyber_alert.log"],
    "log_keywords": ["ALERT", "failed", "critical", "error"],
    "email": {
        "enabled": False,
        "smtp_server": "smtp.gmail.com",
        "smtp_port": 587,
        "use_tls": True,
        "username": "your_email@example.com",
        "password": "CHANGE_ME",
        "to_address": "your_email@example.com"
    }
}


def load_config():
    path = Path(CONFIG_FILE)
    if not path.exists():
        with path.open("w") as f:
            json.dump(DEFAULT_CONFIG, f, indent=4)
        print("[INFO] config.json not found. Default file created. "
              "Edit it if needed and run the script again.")
    with path.open() as f:
        return json.load(f)  


config = load_config()

LOG_FILE = config.get("log_file", "nhs_cyber_alert.log")
HOSTS_TO_PING = config.get("hosts_to_ping", [])
SUSPICIOUS_PORTS = config.get("suspicious_ports", [])
LOOP_INTERVAL = config.get("loop_interval", 600)
LOG_FILES_TO_SCAN = config.get("log_files_to_scan", [])
LOG_KEYWORDS = config.get("log_keywords", [])
# EMAIL SETTINGS (hardcoded to bypass config.json issues)
EMAIL_ENABLED = True
EMAIL_ADDRESS = "bogdanzvaric116@gmail.com"
EMAIL_PASSWORD = "xipmutqzcgjryoho"
TO_ADDRESS = "bogdanzvaric116@gmail.com"

# =========================
# COLOURS
# =========================

class Colours:
    INFO = "\033[92m"    # green
    WARN = "\033[93m"    # yellow
    CRIT = "\033[91m"    # red
    BANNER = "\033[96m"  # cyan
    RESET = "\033[0m"


# =========================
# LOGGING SETUP
# =========================

logging.basicConfig(
    filename=LOG_FILE,
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)


def print_banner():
    line = "=" * 60
    print(Colours.BANNER + line)
    print("      NHS CYBER ALERT MONITORING SYSTEM (EDU v2)")
    print(f"      Host OS: {platform.system()} | Time: {datetime.now()}")
    print(line + Colours.RESET)


# =========================
# EMAIL ALERTS
# =========================

def send_email_alert(subject: str, body: str, is_html: bool = False):
    if not EMAIL_ENABLED:
        return

    try:
        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = EMAIL_ADDRESS
        msg["To"] = TO_ADDRESS

        if is_html:
            # HTML-контент
            msg.add_alternative(body, subtype="html")
        else:
            # Звичайний текст
            msg.set_content(body)

        with smtplib.SMTP("smtp.gmail.com", 587) as server:
            server.starttls()
            server.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
            server.send_message(msg)

        print(f"{Colours.WARN}[EMAIL SENT]{Colours.RESET} {subject}")
        logging.info("Email alert sent successfully.")

    except Exception as e:
        print(f"{Colours.CRIT}[EMAIL ERROR]{Colours.RESET} {e}")
        logging.error(f"Email sending failed: {e}")

# =========================
# UTILS
# =========================

def ping_host(host: str) -> bool:
    param = "-n" if platform.system().lower() == "windows" else "-c"
    try:
        result = subprocess.run(
            ["ping", param, "1", "-w", "2", host],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        return result.returncode == 0
    except Exception as e:
        logging.error(f"Ping error for {host}: {e}")
        return False


def is_port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.
SOCK_STREAM) as s:
        s.settimeout(1)
        try:
            s.connect(("127.0.0.1", port))
            return True
        except (socket.timeout, ConnectionRefusedError, OSError):
            return False

# Список подій для summary-емейлу
ALERT_EVENTS: list = []


def log_alert(message: str, severity: str = "WARNING", source: str = "GENERAL"):
    """Логує подію, показує в консолі і додає в список ALERT_EVENTS."""
    if severity.upper() == "CRITICAL":
        logging.critical(message)
        colour = Colours.CRIT
    else:
        logging.warning(message)
        colour = Colours.WARN

    print(f"{colour}[{severity.upper()}]{Colours.RESET} {message}")

    ALERT_EVENTS.append({
        "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "severity": severity.upper(),
        "source": source,
        "message": message,
    })


def log_info(message: str):
    logging.info(message)
    print(f"[INFO] {message}")


def send_summary_email():
    """Надсилає один HTML-емейл з таблицею всіх ALERT_EVENTS."""
    if not EMAIL_ENABLED:
        return

    if not ALERT_EVENTS:
        # Немає подій – немає звіту
        return

    # Підрахунок загальних цифр
    total_alerts = len(ALERT_EVENTS)
    critical_count = sum(1 for e in ALERT_EVENTS if e["severity"] == "CRITICAL")
    warning_count = sum(1 for e in ALERT_EVENTS if e["severity"] == "WARNING")

    # Підрахунок по джерелах
    host_count = sum(1 for e in ALERT_EVENTS if e["source"] == "HOST")
    port_count = sum(1 for e in ALERT_EVENTS if e["source"] == "PORT")
    log_count = sum(1 for e in ALERT_EVENTS if e["source"] == "LOG")

    # Створюємо HTML-рядки таблиці
    rows = ""
    for event in ALERT_EVENTS:
        colour = "#d9534f" if event["severity"] == "CRITICAL" else "#f0ad4e"
        rows += f"""
        <tr>
            <td>{event['time']}</td>
            <td style="color:{colour}; font-weight:bold;">{event['severity']}</td>
            <td>{event['source']}</td>
            <td>{event['message']}</td>
        </tr>
        """

    # Повний HTML-лист
    html_body = f"""
    <html>
      <body style="font-family: Arial, sans-serif;">
        <h2 style="background:#005EB8; color:white; padding:10px;">
          NHS Cyber Alert Monitoring System
        </h2>

        <p>Підсумковий звіт по скануванню:</p>

        <p><strong>Summary:</strong> total alerts: {total_alerts}
        (CRITICAL: {critical_count}, WARNING: {warning_count})</p>

        <p><strong>By source:</strong>
        HOST: {host_count},
        PORT: {port_count},
        LOG: {log_count}</p>

        <table cellpadding="6" cellspacing="0" border="1" style="border-collapse:collapse; width:100%;">
          <tr style="background:#f5f5f5;">
            <th align="left">Time</th>
            <th align="left">Severity</th>
            <th align="left">Source</th>
            <th align="left">Message</th>
          </tr>
          {rows}
        </table>

        <p style="font-size:12px; color:#777; margin-top:15px;">
          This email was generated automatically by the NHS Cyber Alert Monitoring System (educational project).
        </p>
      </body>
    </html>
    """

    # Надсилаємо як HTML
    send_email_alert(
        subject="NHS Cyber Alert – Summary Report",
        body=html_body,
        is_html=True,
    )


# ============================
# CHECKS
# ============================

def check_hosts():
    log_info("Starting host connectivity checks...")
    for host in HOSTS_TO_PING:
        reachable = ping_host(host)
        if reachable:
            log_info(f"Host reachable: {host}")
        else:
            log_alert(
                f"Host NOT reachable: {host}",
                severity="WARNING",
                source="HOST"
            )


def check_suspicious_ports():
    log_info("Starting suspicious port checks...")
    for port in SUSPICIOUS_PORTS:
        if is_port_open(port):
            log_alert(
                f"Suspicious local port OPEN: {port}",
                severity="CRITICAL",
                source="PORT"
            )
        else:
            log_info(f"Suspicious port closed (OK): {port}")


def scan_log_files():
    if not LOG_FILES_TO_SCAN or not LOG_KEYWORDS:
        return

    log_info("Starting log file scan...")
    for path in LOG_FILES_TO_SCAN:
        if not os.path.exists(path):
            logging.warning(f"Log file not found: {path}")
            continue

        try:
            with open(path, "r", errors="ignore") as f:
                content = f.read()
                for kw in LOG_KEYWORDS:
                    if kw.lower() in content.lower():
                        message = f"Keyword '{kw}' found in log file {path}"
                        log_alert(
                            message,
                            severity="CRITICAL",
                            source="LOG"
                        )
        except Exception as e:
            logging.error(f"Error reading log file {path}: {e}")


def run_full_scan():
    log_info("=== NHS Cyber Alert Scan START ===")

    check_hosts()
    check_suspicious_ports()
    scan_log_files()

    log_info("=== NHS Cyber Alert Scan END ===")

    send_summary_email()


# =========================
# MAIN
# =========================

def main():
    parser = argparse.ArgumentParser(
        description="NHS Cyber Alert Monitoring System (Educational v2)"
    )
    parser.add_argument(
        "--loop",
        action="store_true",
        help=f"Run in continuous monitoring mode (every {LOOP_INTERVAL} seconds)",
    )
    args = parser.parse_args()

    if args.loop:
        while True:
            run_full_scan()
            log_info(f"Sleeping for {LOOP_INTERVAL} seconds before next scan...")
            time.sleep(LOOP_INTERVAL)
    else:
        run_full_scan()


if __name__ == "__main__":
    main()

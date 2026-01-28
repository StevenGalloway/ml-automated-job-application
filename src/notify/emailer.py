from __future__ import annotations
from typing import Dict
import smtplib
from email.mime.text import MIMEText


def send_email(cfg: Dict, subject: str, body: str) -> None:
    email_cfg = (cfg.get("notifications", {}) or {}).get("email", {}) or {}
    if not email_cfg.get("enabled", False):
        return

    msg = MIMEText(body, "plain", "utf-8")
    msg["Subject"] = subject
    msg["From"] = email_cfg["from_email"]
    msg["To"] = ", ".join(email_cfg.get("to_emails", []))

    host = email_cfg["smtp_host"]
    port = int(email_cfg.get("smtp_port", 587))
    use_tls = bool(email_cfg.get("smtp_use_tls", True))

    with smtplib.SMTP(host, port) as server:
        server.ehlo()
        if use_tls:
            server.starttls()
            server.ehlo()
        server.login(email_cfg["smtp_username"], email_cfg["smtp_password"])
        server.sendmail(email_cfg["from_email"], email_cfg.get("to_emails", []), msg.as_string())

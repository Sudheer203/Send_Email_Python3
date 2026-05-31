#!/usr/bin/env python3
"""Send email via SMTP from the command line."""

import argparse
import mimetypes
import os
import smtplib
from email.message import EmailMessage


def send_email(
    smtp_host: str,
    smtp_port: int,
    smtp_username: str,
    smtp_password: str,
    sender: str,
    recipients: list[str],
    subject: str,
    body: str,
    html: str | None = None,
    attachments: list[str] | None = None,
    cc: list[str] | None = None,
    bcc: list[str] | None = None,
    use_tls: bool = True,
) -> None:
    msg = EmailMessage()
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    if cc:
        msg["Cc"] = ", ".join(cc)
    msg["Subject"] = subject
    msg.set_content(body)

    if html:
        msg.add_alternative(html, subtype="html")

    if attachments:
        for path in attachments:
            path = path.strip()
            if not path:
                continue
            if not os.path.isfile(path):
                raise FileNotFoundError(f"Attachment not found: {path}")
            mime_type, encoding = mimetypes.guess_type(path)
            maintype, subtype = (mime_type or "application/octet-stream").split("/", 1)
            with open(path, "rb") as attachment_file:
                msg.add_attachment(
                    attachment_file.read(),
                    maintype=maintype,
                    subtype=subtype,
                    filename=os.path.basename(path),
                )

    if smtp_port == 465:
        server = smtplib.SMTP_SSL(smtp_host, smtp_port, timeout=10)
    else:
        server = smtplib.SMTP(smtp_host, smtp_port, timeout=10)
        if use_tls:
            server.starttls()

    try:
        server.login(smtp_username, smtp_password)
        to_addrs = recipients + (cc or []) + (bcc or [])
        server.send_message(msg, to_addrs=to_addrs)
        print("Email sent successfully.")
    finally:
        server.quit()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Send an email via SMTP.")
    parser.add_argument("--smtp-host", required=False, default=os.environ.get("SMTP_HOST"), help="SMTP server hostname")
    parser.add_argument("--smtp-port", type=int, required=False, default=int(os.environ.get("SMTP_PORT", "587")), help="SMTP server port")
    parser.add_argument("--smtp-username", required=False, default=os.environ.get("SMTP_USERNAME"), help="SMTP username")
    parser.add_argument("--smtp-password", required=False, default=os.environ.get("SMTP_PASSWORD"), help="SMTP password")
    parser.add_argument("--from", dest="sender", required=False, default=os.environ.get("EMAIL_FROM"), help="Sender email address")
    parser.add_argument("--to", required=False, default=os.environ.get("EMAIL_TO"), help="Comma-separated recipient list")
    parser.add_argument("--cc", action="append", default=[], help="CC recipient email address; use multiple times for multiple CC recipients")
    parser.add_argument("--bcc", action="append", default=[], help="BCC recipient email address; use multiple times for multiple BCC recipients")
    parser.add_argument("--subject", required=False, default=os.environ.get("EMAIL_SUBJECT", "Test email"), help="Email subject")
    parser.add_argument("--body", required=False, default=os.environ.get("EMAIL_BODY", "Hello from the email sender script."), help="Plain-text email body")
    parser.add_argument("--html", required=False, default=os.environ.get("EMAIL_HTML"), help="Optional HTML body")
    parser.add_argument("--attach", action="append", default=[], help="Path to attachment file; use multiple times for multiple attachments")
    parser.add_argument("--no-tls", action="store_true", help="Do not use STARTTLS for non-SSL connections")
    return parser.parse_args()


def main() -> None:
    args = parse_args()

    if not args.smtp_host:
        raise SystemExit("Missing SMTP host. Set --smtp-host or SMTP_HOST environment variable.")
    if not args.smtp_username:
        raise SystemExit("Missing SMTP username. Set --smtp-username or SMTP_USERNAME environment variable.")
    if not args.smtp_password:
        raise SystemExit("Missing SMTP password. Set --smtp-password or SMTP_PASSWORD environment variable.")
    if not args.sender:
        raise SystemExit("Missing sender address. Set --from or EMAIL_FROM environment variable.")
    if not args.to:
        raise SystemExit("Missing recipient list. Set --to or EMAIL_TO environment variable.")

    recipients = [recipient.strip() for recipient in args.to.split(",") if recipient.strip()]
    if not recipients:
        raise SystemExit("Recipient list is empty after parsing. Provide at least one recipient.")

    cc = args.cc
    if not cc and os.environ.get("EMAIL_CC"):
        cc = [item.strip() for item in os.environ.get("EMAIL_CC", "").split(",") if item.strip()]

    bcc = args.bcc
    if not bcc and os.environ.get("EMAIL_BCC"):
        bcc = [item.strip() for item in os.environ.get("EMAIL_BCC", "").split(",") if item.strip()]

    all_recipients = recipients + (cc or []) + (bcc or [])

    attachments = args.attach
    if not attachments and os.environ.get("EMAIL_ATTACH"):
        attachments = [item.strip() for item in os.environ.get("EMAIL_ATTACH", "").split(",") if item.strip()]

    send_email(
        smtp_host=args.smtp_host,
        smtp_port=args.smtp_port,
        smtp_username=args.smtp_username,
        smtp_password=args.smtp_password,
        sender=args.sender,
        recipients=recipients,
        subject=args.subject,
        body=args.body,
        html=args.html,
        attachments=attachments,
        cc=cc,
        bcc=bcc,
        use_tls=not args.no_tls,
    )


if __name__ == "__main__":
    main()

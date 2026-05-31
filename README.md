# Email Sender

A small Python CLI for sending email via SMTP, including optional HTML content and file attachments.

## Requirements

- Python 3.10+

## Usage

```bash
python send_email.py \
  --smtp-host smtp.example.com \
  --smtp-port 587 \
  --smtp-username user@example.com \
  --smtp-password secret \
  --from user@example.com \
  --to recipient@example.com \
  --subject "Hello" \
  --body "This is a test email." \
  --html "<p>This is a <strong>test</strong> email.</p>" \
  --cc cc@example.com \
  --bcc bcc@example.com \
  --attach /path/to/file1.pdf \
  --attach /path/to/file2.png
```

## Environment variables

You can also provide values using environment variables:

- `SMTP_HOST`
- `SMTP_PORT`
- `SMTP_USERNAME`
- `SMTP_PASSWORD`
- `EMAIL_FROM`
- `EMAIL_TO`
- `EMAIL_CC`
- `EMAIL_BCC`
- `EMAIL_SUBJECT`
- `EMAIL_BODY`
- `EMAIL_HTML`
- `EMAIL_ATTACH` (comma-separated attachment paths)

## Notes

- The script uses STARTTLS by default for non-SSL SMTP ports.
- Use `--no-tls` to disable STARTTLS if your SMTP server does not support it.

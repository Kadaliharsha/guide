# Email Configuration Guide

## Overview

The RecruitAI system supports sending interview invitation emails to candidates. By default, it runs in **mock mode** (emails are logged but not sent). You can configure it to send real emails via SMTP.

## Configuration Options

### 1. Mock Mode (Default - Recommended for Testing)

By default, emails are **not sent** but logged to the console. This is safe for development and testing.

**No configuration needed** - works out of the box!

### 2. Real Email Sending (Production)

To send real emails, you need to:

1. **Set environment variable:**
   ```bash
   EMAIL_MOCK_MODE=false
   ```

2. **Configure SMTP settings** via environment variables:

#### Gmail Example:
```bash
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password  # Use App Password, not regular password
SENDER_EMAIL=recruitment@company.com
SENDER_NAME=Recruitment Team
USE_TLS=true
```

#### Outlook/Office365 Example:
```bash
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
SMTP_USERNAME=your-email@company.com
SMTP_PASSWORD=your-password
SENDER_EMAIL=recruitment@company.com
SENDER_NAME=Recruitment Team
USE_TLS=true
```

#### Custom SMTP Server:
```bash
SMTP_SERVER=mail.yourcompany.com
SMTP_PORT=587  # or 465 for SSL
SMTP_USERNAME=your-username
SMTP_PASSWORD=your-password
SENDER_EMAIL=recruitment@company.com
SENDER_NAME=Recruitment Team
USE_TLS=true  # or false for SSL on port 465
```

## Setting Environment Variables

### Windows (PowerShell):
```powershell
$env:EMAIL_MOCK_MODE="false"
$env:SMTP_SERVER="smtp.gmail.com"
$env:SMTP_USERNAME="your-email@gmail.com"
$env:SMTP_PASSWORD="your-app-password"
$env:SENDER_EMAIL="recruitment@company.com"
```

### Linux/Mac:
```bash
export EMAIL_MOCK_MODE=false
export SMTP_SERVER=smtp.gmail.com
export SMTP_USERNAME=your-email@gmail.com
export SMTP_PASSWORD=your-app-password
export SENDER_EMAIL=recruitment@company.com
```

### Using .env file (Recommended):

1. Create a `.env` file in the `backend/` directory
2. Add your configuration:
   ```
   EMAIL_MOCK_MODE=false
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-app-password
   SENDER_EMAIL=recruitment@company.com
   SENDER_NAME=Recruitment Team
   USE_TLS=true
   ```

3. Install python-dotenv:
   ```bash
   pip install python-dotenv
   ```

4. Load in your code (add to `api.py` or `email_service.py`):
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

## Gmail Setup (App Password)

If using Gmail, you **must** use an App Password, not your regular password:

1. Go to your Google Account settings
2. Enable 2-Step Verification
3. Go to App Passwords
4. Generate a new app password for "Mail"
5. Use this 16-character password in `SMTP_PASSWORD`

## How It Works

1. **When scheduling an interview:**
   - System tries to extract email from candidate profile (if parsed from resume)
   - If not found, you can provide email in the scheduling form
   - Email is sent automatically when interview is scheduled

2. **Email Content:**
   - Professional HTML email template
   - Includes interview details (date, time, interviewer, type)
   - Includes any additional notes
   - Plain text fallback for email clients that don't support HTML

3. **Email Status:**
   - `email_sent: true` - Email was sent successfully
   - `email_sent: false` - Email was not sent (check logs for reason)

## Default Sender Information

- **Default Sender Email:** `recruitment@company.com`
- **Default Sender Name:** `Recruitment Team`

You can override these via environment variables:
- `SENDER_EMAIL` - Email address that appears as sender
- `SENDER_NAME` - Name that appears as sender

## Testing

1. **Test in Mock Mode:**
   - Leave `EMAIL_MOCK_MODE=true` (default)
   - Schedule an interview
   - Check console output for email preview

2. **Test Real Email:**
   - Set `EMAIL_MOCK_MODE=false`
   - Configure SMTP settings
   - Schedule an interview with a test email address
   - Verify email is received

## Troubleshooting

### Email not sending?
1. Check `EMAIL_MOCK_MODE` is set to `false`
2. Verify SMTP credentials are correct
3. Check firewall/network allows SMTP connections
4. For Gmail, ensure you're using App Password, not regular password
5. Check console logs for error messages

### Email sent but not received?
1. Check spam/junk folder
2. Verify recipient email address is correct
3. Check sender email reputation (some providers block unknown senders)

## Security Notes

- **Never commit `.env` file to git** - it contains sensitive credentials
- Use App Passwords for Gmail (more secure than regular passwords)
- Consider using environment-specific configuration for production
- For production, consider using email services like SendGrid, AWS SES, or Mailgun instead of direct SMTP


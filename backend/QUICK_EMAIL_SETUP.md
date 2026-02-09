# Quick Email Setup Guide

## Current Status: Mock Mode (Emails NOT Sent)

By default, the system is in **mock mode** - emails are logged to the console but NOT actually sent.

## To Enable Real Email Sending:

### Option 1: Set Environment Variables (Windows PowerShell)

```powershell
$env:EMAIL_MOCK_MODE="false"
$env:SMTP_SERVER="smtp.gmail.com"
$env:SMTP_PORT="587"
$env:SMTP_USERNAME="your-email@gmail.com"
$env:SMTP_PASSWORD="your-app-password"
$env:SENDER_EMAIL="your-email@gmail.com"
$env:SENDER_NAME="Recruitment Team"
```

Then restart your FastAPI server.

### Option 2: Create a `.env` file (Recommended)

1. Create a file named `.env` in the `backend/` folder
2. Add these lines:

```env
EMAIL_MOCK_MODE=false
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SENDER_EMAIL=your-email@gmail.com
SENDER_NAME=Recruitment Team
USE_TLS=true
```

3. Install python-dotenv:
```bash
pip install python-dotenv
```

4. Update `email_service.py` to load `.env` file (add at the top):
```python
from dotenv import load_dotenv
load_dotenv()
```

### For Gmail Users:

1. **Enable 2-Step Verification** in your Google Account
2. **Generate an App Password**:
   - Go to: https://myaccount.google.com/apppasswords
   - Select "Mail" and "Other (Custom name)"
   - Enter "RecruitAI" and click Generate
   - Copy the 16-character password
   - Use this as your `SMTP_PASSWORD` (NOT your regular Gmail password)

### For Outlook/Office 365:

```env
EMAIL_MOCK_MODE=false
SMTP_SERVER=smtp.office365.com
SMTP_PORT=587
SMTP_USERNAME=your-email@outlook.com
SMTP_PASSWORD=your-password
SENDER_EMAIL=your-email@outlook.com
SENDER_NAME=Recruitment Team
USE_TLS=true
```

### Verify It's Working:

1. Check the console output when scheduling an interview
2. If you see "📧 EMAIL (MOCK MODE) - NOT SENT" → Still in mock mode
3. If you see "Email sent successfully" → Real emails are being sent
4. Check your spam folder if email doesn't arrive

### Troubleshooting:

- **"Authentication failed"**: Check your SMTP credentials
- **"Connection refused"**: Check SMTP server and port
- **Gmail blocking**: Use App Password, not regular password
- **Email not received**: Check spam folder, verify recipient email


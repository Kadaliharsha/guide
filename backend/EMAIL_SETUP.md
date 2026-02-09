# Email Setup Guide for Interview Scheduling

## How Scheduling & Email Works

### Current Implementation

1. **Mock Mode (Default)**:
   - Emails are **logged to console** but **NOT sent**
   - Safe for development and testing
   - No configuration needed

2. **Real Email Mode**:
   - Sends actual emails via SMTP
   - Requires email server configuration
   - See `EMAIL_CONFIG.md` for setup instructions

### Email Flow

1. **When you schedule an interview:**
   ```
   User clicks "Schedule" → 
   Fills form (date, time, interviewer, etc.) →
   Optionally provides candidate email →
   System tries to extract email from resume →
   Email is sent (or logged in mock mode) →
   Interview is stored
   ```

2. **Email Extraction:**
   - System automatically extracts email from resume during parsing
   - If email is in resume → used automatically
   - If not found → you can provide it in the scheduling form
   - If still not provided → interview scheduled but email not sent

3. **Email Content:**
   - Professional HTML email template
   - Includes all interview details
   - Plain text fallback included

### Default Sender Configuration

The system uses these **default values** (can be overridden via environment variables):

- **Sender Email**: `recruitment@company.com`
- **Sender Name**: `Recruitment Team`
- **SMTP Server**: `smtp.gmail.com` (default, can be changed)
- **SMTP Port**: `587` (default, can be changed)

### Quick Setup for Real Emails

1. **Create `.env` file in `backend/` directory:**
   ```env
   EMAIL_MOCK_MODE=false
   SMTP_SERVER=smtp.gmail.com
   SMTP_PORT=587
   SMTP_USERNAME=your-email@gmail.com
   SMTP_PASSWORD=your-app-password
   SENDER_EMAIL=recruitment@company.com
   SENDER_NAME=Recruitment Team
   USE_TLS=true
   ```

2. **Install python-dotenv (optional, for .env file support):**
   ```bash
   pip install python-dotenv
   ```

3. **Add to `email_service.py` (if using .env):**
   ```python
   from dotenv import load_dotenv
   load_dotenv()
   ```

### Testing

**Test in Mock Mode (Recommended):**
- Leave `EMAIL_MOCK_MODE=true` (default)
- Schedule an interview
- Check console output - you'll see the email content logged

**Test Real Email:**
- Set `EMAIL_MOCK_MODE=false`
- Configure SMTP settings
- Schedule interview with a test email
- Verify email is received

### Important Notes

- **Gmail requires App Passwords** - not your regular password
- **Never commit `.env` file** to git (contains sensitive credentials)
- **Mock mode is safe** - no emails sent, just logged
- **Email extraction from resume** - works automatically if email is in the resume text


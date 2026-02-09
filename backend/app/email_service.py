"""
Email service for sending interview invitations and notifications.
Supports SMTP and can be extended to support email APIs (SendGrid, AWS SES, etc.)
"""
import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Optional
from datetime import datetime

# Try to load .env file if python-dotenv is available
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass  # python-dotenv not installed, use environment variables directly

# Email configuration - can be set via environment variables
EMAIL_CONFIG = {
    "smtp_server": os.getenv("SMTP_SERVER", "smtp.gmail.com"),
    "smtp_port": int(os.getenv("SMTP_PORT", "587")),
    "smtp_username": os.getenv("SMTP_USERNAME", ""),
    "smtp_password": os.getenv("SMTP_PASSWORD", ""),
    "sender_email": os.getenv("SENDER_EMAIL", "recruitment@company.com"),
    "sender_name": os.getenv("SENDER_NAME", "Recruitment Team"),
    "use_tls": os.getenv("USE_TLS", "true").lower() == "true",
    "mock_mode": os.getenv("EMAIL_MOCK_MODE", "true").lower() == "true"  # Set to false to send real emails
}


def get_email_config() -> dict:
    """Get email configuration."""
    return EMAIL_CONFIG


def send_email(
    to_email: str,
    subject: str,
    body_html: str,
    body_text: Optional[str] = None,
    cc_emails: Optional[list] = None
) -> tuple[bool, str]:
    """
    Send an email using SMTP.
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        body_html: HTML email body
        body_text: Plain text email body (optional, auto-generated from HTML if not provided)
        cc_emails: List of CC email addresses (optional)
        
    Returns:
        Tuple of (success: bool, message: str)
    """
    config = get_email_config()
    
    # If mock mode is enabled, just log the email
    if config["mock_mode"]:
        print(f"\n{'='*60}")
        print(f"📧 EMAIL (MOCK MODE) - NOT SENT")
        print(f"{'='*60}")
        print(f"To: {to_email}")
        if cc_emails:
            print(f"CC: {', '.join(cc_emails)}")
        print(f"Subject: {subject}")
        print(f"From: {config['sender_name']} <{config['sender_email']}>")
        print(f"\n{body_text or body_html}")
        print(f"{'='*60}\n")
        return True, "Email logged (mock mode)"
    
    # Real email sending
    try:
        # Create message
        msg = MIMEMultipart('alternative')
        msg['Subject'] = subject
        msg['From'] = f"{config['sender_name']} <{config['sender_email']}>"
        msg['To'] = to_email
        if cc_emails:
            msg['Cc'] = ', '.join(cc_emails)
        
        # Add body
        if body_text:
            msg.attach(MIMEText(body_text, 'plain'))
        msg.attach(MIMEText(body_html, 'html'))
        
        # Connect to SMTP server
        if config["use_tls"]:
            server = smtplib.SMTP(config["smtp_server"], config["smtp_port"])
            server.starttls()
        else:
            server = smtplib.SMTP_SSL(config["smtp_server"], config["smtp_port"])
        
        # Login if credentials provided
        if config["smtp_username"] and config["smtp_password"]:
            server.login(config["smtp_username"], config["smtp_password"])
        
        # Send email
        recipients = [to_email]
        if cc_emails:
            recipients.extend(cc_emails)
        
        server.send_message(msg)
        server.quit()
        
        return True, "Email sent successfully"
        
    except Exception as e:
        error_msg = f"Failed to send email: {str(e)}"
        print(f"ERROR: {error_msg}")
        return False, error_msg


def generate_interview_invite_html(scheduled_interview, candidate_email: str = None) -> tuple[str, str]:
    """
    Generate HTML and text versions of interview invitation email.
    
    Args:
        scheduled_interview: ScheduledInterview object
        candidate_email: Candidate email address (optional)
        
    Returns:
        Tuple of (html_body, text_body)
    """
    candidate_name = scheduled_interview.candidate_name
    interview_date = scheduled_interview.interview_date
    interview_time = scheduled_interview.interview_time
    interview_type = scheduled_interview.interview_type
    interviewer_name = scheduled_interview.interviewer_name
    notes = scheduled_interview.notes
    
    # Format date nicely
    try:
        date_obj = datetime.strptime(interview_date, "%Y-%m-%d")
        formatted_date = date_obj.strftime("%B %d, %Y")
    except:
        formatted_date = interview_date
    
    # HTML version
    html_body = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; line-height: 1.6; color: #333; }}
            .container {{ max-width: 600px; margin: 0 auto; padding: 20px; }}
            .header {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 20px; text-align: center; border-radius: 8px 8px 0 0; }}
            .content {{ background: #f9f9f9; padding: 30px; border-radius: 0 0 8px 8px; }}
            .details {{ background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #667eea; }}
            .detail-row {{ margin: 10px 0; }}
            .detail-label {{ font-weight: bold; color: #667eea; }}
            .footer {{ text-align: center; margin-top: 30px; color: #666; font-size: 0.9em; }}
            .button {{ display: inline-block; padding: 12px 24px; background: #667eea; color: white; text-decoration: none; border-radius: 6px; margin: 20px 0; }}
        </style>
    </head>
    <body>
        <div class="container">
            <div class="header">
                <h1>Interview Invitation</h1>
                <p>Guidewire Business Analyst Position</p>
            </div>
            <div class="content">
                <p>Dear {candidate_name},</p>
                
                <p>Thank you for your interest in the <strong>Guidewire Business Analyst</strong> position.</p>
                
                <p>We are pleased to invite you for an interview:</p>
                
                <div class="details">
                    <div class="detail-row">
                        <span class="detail-label">📅 Date:</span> {formatted_date}
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">🕐 Time:</span> {interview_time}
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">👤 Interviewer:</span> {interviewer_name}
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">📋 Type:</span> {interview_type} Interview
                    </div>
                </div>
                
                {f'<p><strong>Additional Notes:</strong> {notes}</p>' if notes else ''}
                
                <p>Please confirm your availability at your earliest convenience.</p>
                
                <p>We look forward to speaking with you!</p>
                
                <p>Best regards,<br>
                <strong>Recruitment Team</strong></p>
                
                <div class="footer">
                    <p>This is an automated message. Please do not reply to this email.</p>
                    <p>If you have any questions, please contact the recruitment team.</p>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    # Plain text version
    text_body = f"""
Interview Invitation - Guidewire Business Analyst Position

Dear {candidate_name},

Thank you for your interest in the Guidewire Business Analyst position.

We are pleased to invite you for an interview:

Interview Details:
- Date: {formatted_date}
- Time: {interview_time}
- Interviewer: {interviewer_name}
- Type: {interview_type} Interview

{f'Additional Notes: {notes}' if notes else ''}

Please confirm your availability at your earliest convenience.

We look forward to speaking with you!

Best regards,
Recruitment Team

---
This is an automated message. Please do not reply to this email.
If you have any questions, please contact the recruitment team.
    """.strip()
    
    return html_body, text_body


def send_interview_invite(
    scheduled_interview,
    candidate_email: str,
    cc_emails: Optional[list] = None
) -> tuple[bool, str]:
    """
    Send interview invitation email to candidate.
    
    Args:
        scheduled_interview: ScheduledInterview object
        candidate_email: Candidate email address
        cc_emails: Optional list of CC emails (e.g., recruiter, hiring manager)
        
    Returns:
        Tuple of (success: bool, message: str)
    """
    config = get_email_config()
    
    subject = f"Interview Invitation - Guidewire BA Position - {scheduled_interview.interview_date}"
    
    html_body, text_body = generate_interview_invite_html(scheduled_interview, candidate_email)
    
    success, message = send_email(
        to_email=candidate_email,
        subject=subject,
        body_html=html_body,
        body_text=text_body,
        cc_emails=cc_emails
    )
    
    return success, message


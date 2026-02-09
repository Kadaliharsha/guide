# PowerShell script to set up email environment variables
# Run this before starting your FastAPI server

# Set email to real mode (not mock)
$env:EMAIL_MOCK_MODE="false"

# Gmail Configuration (Example)
$env:SMTP_SERVER="smtp.gmail.com"
$env:SMTP_PORT="587"
$env:SMTP_USERNAME="your-email@gmail.com"
$env:SMTP_PASSWORD="your-app-password"  # Use Gmail App Password, not regular password
$env:SENDER_EMAIL="your-email@gmail.com"
$env:SENDER_NAME="Recruitment Team"
$env:USE_TLS="true"

Write-Host "Email environment variables set!" -ForegroundColor Green
Write-Host "EMAIL_MOCK_MODE: $env:EMAIL_MOCK_MODE" -ForegroundColor Yellow
Write-Host ""
Write-Host "Now start your FastAPI server:" -ForegroundColor Cyan
Write-Host "  cd backend" -ForegroundColor White
Write-Host "  python run.py" -ForegroundColor White


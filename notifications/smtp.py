import smtplib
from email.mime.text import MIMEText
import os

def send_email(opportunity):
    """Send an email notification for a given opportunity.
    If any exception occurs, the calling code should decide whether to mark it as notified."""
    try:
        msg = MIMEText(
            f"Title: {opportunity['title']}\n"
            f"Organization: {opportunity['organization']}\n"
            f"URL: {opportunity['url']}\n"
            f"Relevance Score: {opportunity['relevance_score']}"
        )
        msg['Subject'] = f"New opportunity: {opportunity['title']}"
        msg['From'] = os.getenv('SMTP_FROM')
        msg['To'] = os.getenv('SMTP_RECIPIENT')

        with smtplib.SMTP(os.getenv('SMTP_SERVER'), int(os.getenv('SMTP_PORT'))) as server:
            server.starttls()
            server.login(os.getenv('SMTP_USER'), os.getenv('SMTP_APP_PASSWORD'))
            server.send_message(msg)
    except Exception as e:
        # Propagate the exception; the caller decides whether to mark as notified
        raise e
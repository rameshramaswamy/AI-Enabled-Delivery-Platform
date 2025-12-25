import os
from sendgrid import SendGridAPIClient
from sendgrid.helpers.mail import Mail
from .protocol import ICommunicationConnector
from src.common.resilience import enterprise_retry
from src.common.logging.logger import logger

class ProductionEmailConnector(ICommunicationConnector):
    def __init__(self, api_key: str):
        self.sg = SendGridAPIClient(api_key)
        self.from_email = os.getenv("OUTREACH_EMAIL_SENDER")

    @enterprise_retry
    async def send(self, recipient_id: str, content: str, subject: str = None) -> bool:
        message = Mail(
            from_email=self.from_email,
            to_emails=recipient_id, # Assume recipient_id is the email address
            subject=subject or "New Opportunity",
            plain_text_content=content
        )
        try:
            response = self.sg.send(message)
            return response.status_code in [200, 201, 202]
        except Exception as e:
            logger.error("email_delivery_failed", error=str(e), recipient=recipient_id)
            return False

    async def check_replies(self, recipient_id: str) -> str:
        # In production, this uses SendGrid Inbound Parse or an IMAP poller
        return None
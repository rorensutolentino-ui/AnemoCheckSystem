"""
Email Service Module - REST API Email Provider
Replaces SMTP with REST API email services for better hosting compatibility.
Supports multiple providers: SendGrid, Mailgun, Resend, Amazon SES, etc.
"""

import requests
import json
import logging
from typing import Dict, List, Optional, Tuple
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import base64

logger = logging.getLogger(__name__)

class EmailService:
    """Unified email service supporting multiple REST API providers."""
    
    def __init__(self, provider: str = 'sendgrid', api_key: str = '', 
                 from_email: str = '', from_name: str = 'AnemoCheck'):
        """
        Initialize email service with provider configuration.
        
        Args:
            provider: Email provider ('sendgrid', 'mailgun', 'resend', 'ses', 'mailjet')
            api_key: API key for the email provider
            from_email: Sender email address
            from_name: Sender name
        """
        self.provider = provider.lower()
        self.api_key = api_key
        self.from_email = from_email
        self.from_name = from_name
        
        # Provider-specific configurations
        self.endpoints = {
            'sendgrid': 'https://api.sendgrid.com/v3/mail/send',
            'mailgun': 'https://api.mailgun.net/v3/{domain}/messages',
            'resend': 'https://api.resend.com/emails',
            'mailjet': 'https://api.mailjet.com/v3.1/send',
            'ses': 'https://email.{region}.amazonaws.com/v2/email/outbound-emails'
        }
        
        self.headers = {
            'sendgrid': {'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
            'mailgun': {'Authorization': f'Basic {base64.b64encode(f"api:{api_key}".encode()).decode()}'},
            'resend': {'Authorization': f'Bearer {api_key}', 'Content-Type': 'application/json'},
            'mailjet': {'Content-Type': 'application/json'},
            'ses': {'Authorization': f'AWS4-HMAC-SHA256 {api_key}', 'Content-Type': 'application/json'}
        }
    
    def send_email(self, to_email: str, subject: str, html_content: str = '', 
                   text_content: str = '', to_name: str = '') -> Tuple[bool, str]:
        """
        Send email using the configured provider.
        
        Args:
            to_email: Recipient email address
            subject: Email subject
            html_content: HTML email content
            text_content: Plain text email content
            to_name: Recipient name
            
        Returns:
            Tuple of (success: bool, message: str)
        """
        try:
            if self.provider == 'sendgrid':
                return self._send_sendgrid(to_email, subject, html_content, text_content, to_name)
            elif self.provider == 'mailgun':
                return self._send_mailgun(to_email, subject, html_content, text_content, to_name)
            elif self.provider == 'resend':
                return self._send_resend(to_email, subject, html_content, text_content, to_name)
            elif self.provider == 'mailjet':
                return self._send_mailjet(to_email, subject, html_content, text_content, to_name)
            elif self.provider == 'ses':
                return self._send_ses(to_email, subject, html_content, text_content, to_name)
            else:
                return False, f"Unsupported email provider: {self.provider}"
                
        except Exception as e:
            logger.error(f"Email sending failed: {str(e)}")
            return False, f"Email sending failed: {str(e)}"
    
    def _send_sendgrid(self, to_email: str, subject: str, html_content: str, 
                      text_content: str, to_name: str) -> Tuple[bool, str]:
        """Send email via SendGrid API."""
        payload = {
            "personalizations": [{
                "to": [{"email": to_email, "name": to_name or ""}],
                "subject": subject
            }],
            "from": {"email": self.from_email, "name": self.from_name},
            "content": []
        }
        
        if html_content:
            payload["content"].append({"type": "text/html", "value": html_content})
        if text_content:
            payload["content"].append({"type": "text/plain", "value": text_content})
        
        response = requests.post(
            self.endpoints['sendgrid'],
            headers=self.headers['sendgrid'],
            json=payload,
            timeout=30
        )
        
        if response.status_code == 202:
            return True, "Email sent successfully via SendGrid"
        else:
            return False, f"SendGrid error: {response.status_code} - {response.text}"
    
    def _send_mailgun(self, to_email: str, subject: str, html_content: str, 
                     text_content: str, to_name: str) -> Tuple[bool, str]:
        """Send email via Mailgun API."""
        # Extract domain from from_email (e.g., "noreply@example.com" -> "example.com")
        domain = self.from_email.split('@')[1]
        endpoint = self.endpoints['mailgun'].format(domain=domain)
        
        data = {
            "from": f"{self.from_name} <{self.from_email}>",
            "to": f"{to_name} <{to_email}>" if to_name else to_email,
            "subject": subject
        }
        
        if html_content:
            data["html"] = html_content
        if text_content:
            data["text"] = text_content
        
        response = requests.post(
            endpoint,
            headers=self.headers['mailgun'],
            data=data,
            timeout=30
        )
        
        if response.status_code == 200:
            return True, "Email sent successfully via Mailgun"
        else:
            return False, f"Mailgun error: {response.status_code} - {response.text}"
    
    def _send_resend(self, to_email: str, subject: str, html_content: str, 
                    text_content: str, to_name: str) -> Tuple[bool, str]:
        """Send email via Resend API."""
        payload = {
            "from": f"{self.from_name} <{self.from_email}>",
            "to": [to_email],
            "subject": subject
        }
        
        if html_content:
            payload["html"] = html_content
        if text_content:
            payload["text"] = text_content
        
        response = requests.post(
            self.endpoints['resend'],
            headers=self.headers['resend'],
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            return True, "Email sent successfully via Resend"
        else:
            return False, f"Resend error: {response.status_code} - {response.text}"
    
    def _send_mailjet(self, to_email: str, subject: str, html_content: str, 
                     text_content: str, to_name: str) -> Tuple[bool, str]:
        """Send email via Mailjet API."""
        # Mailjet uses API key and secret key
        api_key, secret_key = self.api_key.split(':') if ':' in self.api_key else (self.api_key, '')
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Basic {base64.b64encode(f"{api_key}:{secret_key}".encode()).decode()}'
        }
        
        payload = {
            "Messages": [{
                "From": {"Email": self.from_email, "Name": self.from_name},
                "To": [{"Email": to_email, "Name": to_name or ""}],
                "Subject": subject,
                "HTMLPart": html_content or text_content,
                "TextPart": text_content or html_content
            }]
        }
        
        response = requests.post(
            self.endpoints['mailjet'],
            headers=headers,
            json=payload,
            timeout=30
        )
        
        if response.status_code == 200:
            return True, "Email sent successfully via Mailjet"
        else:
            return False, f"Mailjet error: {response.status_code} - {response.text}"
    
    def _send_ses(self, to_email: str, subject: str, html_content: str, 
                  text_content: str, to_name: str) -> Tuple[bool, str]:
        """Send email via Amazon SES API."""
        # Note: SES requires AWS SDK for proper authentication
        # This is a simplified implementation
        payload = {
            "Destination": {"ToAddresses": [to_email]},
            "Message": {
                "Subject": {"Data": subject},
                "Body": {}
            },
            "Source": self.from_email
        }
        
        if html_content:
            payload["Message"]["Body"]["Html"] = {"Data": html_content}
        if text_content:
            payload["Message"]["Body"]["Text"] = {"Data": text_content}
        
        # Note: This would need proper AWS authentication
        return False, "SES implementation requires AWS SDK - please use AWS SDK for SES"


def create_email_service_from_settings(db_settings: Dict[str, str]) -> Optional[EmailService]:
    """
    Create EmailService instance from database settings.
    
    Args:
        db_settings: Dictionary containing email settings from database
        
    Returns:
        EmailService instance or None if not configured
    """
    try:
        provider = db_settings.get('email_provider', 'sendgrid').lower()
        api_key = db_settings.get('email_api_key', '')
        from_email = db_settings.get('email_from_address', '')
        from_name = db_settings.get('email_from_name', 'AnemoCheck')
        
        if not api_key or not from_email:
            logger.warning("Email service not configured - missing API key or from email")
            return None
        
        return EmailService(
            provider=provider,
            api_key=api_key,
            from_email=from_email,
            from_name=from_name
        )
        
    except Exception as e:
        logger.error(f"Failed to create email service: {str(e)}")
        return None


def send_email_via_api(to_email: str, subject: str, html_content: str = '', 
                      text_content: str = '', to_name: str = '', 
                      db_settings: Dict[str, str] = None) -> Tuple[bool, str]:
    """
    Convenience function to send email using API service.
    
    Args:
        to_email: Recipient email address
        subject: Email subject
        html_content: HTML email content
        text_content: Plain text email content
        to_name: Recipient name
        db_settings: Database settings dictionary
        
    Returns:
        Tuple of (success: bool, message: str)
    """
    if not db_settings:
        return False, "No database settings provided"
    
    email_service = create_email_service_from_settings(db_settings)
    if not email_service:
        return False, "Email service not configured"
    
    return email_service.send_email(to_email, subject, html_content, text_content, to_name)

"""
Notification service for sending alerts via multiple channels.
Supports email, WhatsApp, Telegram, and SMS notifications.
"""

import json
import smtplib
import requests
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from drone_monitor.core.config import get_config
from ..core.logger import get_logger


logger = get_logger(__name__)


@dataclass
class NotificationResult:
    """Result of a notification attempt."""
    success: bool
    channel: str
    message: str
    timestamp: str = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now().isoformat()


class NotificationService:
    """Service for sending notifications through multiple channels."""
    
    def __init__(self):
        self.config = get_config().notifications
    
    def send_email(
        self,
        subject: str,
        body: str,
        recipients: Optional[List[str]] = None
    ) -> NotificationResult:
        """
        Send email notification.
        
        Args:
            subject: Email subject
            body: Email body content
            recipients: List of email addresses (uses config if not provided)
        
        Returns:
            NotificationResult with success status and details
        """
        if not self.config.email_enabled:
            return NotificationResult(
                success=False,
                channel="email",
                message="Email notifications are disabled"
            )
        
        if not recipients:
            recipients = self.config.email_recipients
        
        if not recipients:
            return NotificationResult(
                success=False,
                channel="email",
                message="No email recipients configured"
            )
        
        try:
            msg = MIMEMultipart()
            msg['From'] = self.config.email_username
            msg['To'] = ', '.join(recipients)
            msg['Subject'] = subject
            
            msg.attach(MIMEText(body, 'plain', 'utf-8'))
            
            with smtplib.SMTP(
                self.config.email_smtp_server,
                self.config.email_smtp_port
            ) as server:
                server.starttls()
                server.login(
                    self.config.email_username,
                    self.config.email_password
                )
                server.send_message(msg)
            
            logger.info(f"Email sent successfully to {recipients}")
            return NotificationResult(
                success=True,
                channel="email",
                message=f"Email sent to {len(recipients)} recipients"
            )
            
        except Exception as e:
            error_msg = f"Failed to send email: {str(e)}"
            logger.error(error_msg)
            return NotificationResult(
                success=False,
                channel="email",
                message=error_msg
            )
    
    def send_whatsapp(
        self,
        message: str,
        recipients: Optional[List[str]] = None
    ) -> NotificationResult:
        """
        Send WhatsApp Business API notification.
        
        Args:
            message: Message to send
            recipients: List of phone numbers (uses config if not provided)
        
        Returns:
            NotificationResult with success status and details
        """
        if not self.config.whatsapp_enabled:
            return NotificationResult(
                success=False,
                channel="whatsapp",
                message="WhatsApp notifications are disabled"
            )
        
        if not recipients:
            recipients = self.config.whatsapp_recipients
        
        if not recipients:
            return NotificationResult(
                success=False,
                channel="whatsapp",
                message="No WhatsApp recipients configured"
            )
        
        try:
            headers = {
                'Authorization': f'Bearer {self.config.whatsapp_api_key}',
                'Content-Type': 'application/json'
            }
            
            success_count = 0
            for recipient in recipients:
                payload = {
                    'messaging_product': 'whatsapp',
                    'to': recipient,
                    'type': 'text',
                    'text': {'body': message}
                }
                
                response = requests.post(
                    self.config.whatsapp_api_url,
                    headers=headers,
                    json=payload,
                    timeout=30
                )
                
                if response.status_code in [200, 201]:
                    success_count += 1
            
            logger.info(f"WhatsApp message sent to {success_count}/{len(recipients)} recipients")
            return NotificationResult(
                success=success_count > 0,
                channel="whatsapp",
                message=f"Sent to {success_count}/{len(recipients)} recipients"
            )
            
        except Exception as e:
            error_msg = f"Failed to send WhatsApp: {str(e)}"
            logger.error(error_msg)
            return NotificationResult(
                success=False,
                channel="whatsapp",
                message=error_msg
            )
    
    def send_telegram(
        self,
        message: str,
        chat_ids: Optional[List[str]] = None
    ) -> NotificationResult:
        """
        Send Telegram bot message.
        
        Args:
            message: Message to send
            chat_ids: List of Telegram chat IDs (uses config if not provided)
        
        Returns:
            NotificationResult with success status and details
        """
        if not self.config.telegram_enabled:
            return NotificationResult(
                success=False,
                channel="telegram",
                message="Telegram notifications are disabled"
            )
        
        if not chat_ids:
            chat_ids = self.config.telegram_chat_ids
        
        if not chat_ids:
            return NotificationResult(
                success=False,
                channel="telegram",
                message="No Telegram chat IDs configured"
            )
        
        try:
            success_count = 0
            for chat_id in chat_ids:
                url = f"https://api.telegram.org/bot{self.config.telegram_bot_token}/sendMessage"
                payload = {
                    'chat_id': chat_id,
                    'text': message,
                    'parse_mode': 'HTML'
                }
                
                response = requests.post(url, json=payload, timeout=30)
                
                if response.status_code == 200:
                    success_count += 1
            
            logger.info(f"Telegram message sent to {success_count}/{len(chat_ids)} chats")
            return NotificationResult(
                success=success_count > 0,
                channel="telegram",
                message=f"Sent to {success_count}/{len(chat_ids)} chats"
            )
            
        except Exception as e:
            error_msg = f"Failed to send Telegram: {str(e)}"
            logger.error(error_msg)
            return NotificationResult(
                success=False,
                channel="telegram",
                message=error_msg
            )
    
    def send_sms(
        self,
        message: str,
        recipients: Optional[List[str]] = None
    ) -> NotificationResult:
        """
        Send SMS notification.
        
        Args:
            message: Message to send
            recipients: List of phone numbers (uses config if not provided)
        
        Returns:
            NotificationResult with success status and details
        """
        if not self.config.sms_enabled:
            return NotificationResult(
                success=False,
                channel="sms",
                message="SMS notifications are disabled"
            )
        
        if not recipients:
            recipients = self.config.sms_recipients
        
        if not recipients:
            return NotificationResult(
                success=False,
                channel="sms",
                message="No SMS recipients configured"
            )
        
        try:
            headers = {
                'Authorization': f'Bearer {self.config.sms_api_key}',
                'Content-Type': 'application/json'
            }
            
            success_count = 0
            for recipient in recipients:
                payload = {
                    'to': recipient,
                    'message': message
                }
                
                response = requests.post(
                    self.config.sms_api_url,
                    headers=headers,
                    json=payload,
                    timeout=30
                )
                
                if response.status_code in [200, 201]:
                    success_count += 1
            
            logger.info(f"SMS sent to {success_count}/{len(recipients)} recipients")
            return NotificationResult(
                success=success_count > 0,
                channel="sms",
                message=f"Sent to {success_count}/{len(recipients)} recipients"
            )
            
        except Exception as e:
            error_msg = f"Failed to send SMS: {str(e)}"
            logger.error(error_msg)
            return NotificationResult(
                success=False,
                channel="sms",
                message=error_msg
            )
    
    def send_emergency_alert(
        self,
        event_data: Dict[str, Any]
    ) -> List[NotificationResult]:
        """
        Send emergency alert through all enabled channels.
        
        Args:
            event_data: Dictionary with event information
        
        Returns:
            List of NotificationResult for each channel
        """
        results = []
        
        # Build message
        message = self._build_emergency_message(event_data)
        
        # Send to all enabled channels
        if self.config.email_enabled:
            results.append(self.send_email(
                subject=f"🚨 ALERTA DE EMERGENCIA - {event_data.get('location', 'Unknown')}",
                body=message
            ))
        
        if self.config.whatsapp_enabled:
            results.append(self.send_whatsapp(message=message))
        
        if self.config.telegram_enabled:
            results.append(self.send_telegram(message=message))
        
        if self.config.sms_enabled:
            # Truncate for SMS
            sms_message = message[:160] if len(message) > 160 else message
            results.append(self.send_sms(message=sms_message))
        
        return results
    
    def _build_emergency_message(self, event_data: Dict[str, Any]) -> str:
        """Build formatted emergency message."""
        lines = [
            "🚨 **ALERTA DE EMERGENCIA** 🚨",
            "",
            f"📍 Ubicación: {event_data.get('location', 'Unknown')}",
            f"📅 Fecha/Hora: {event_data.get('timestamp', 'Unknown')}",
            f"👤 Operador: {event_data.get('operator_name', 'Unknown')}",
            f"🆔 ID Operador: {event_data.get('operator_id', 'Unknown')}",
            "",
            f"📝 Descripción: {event_data.get('description', 'No description')}",
            "",
            f"📌 Coordenadas:",
            f"   Lat: {event_data.get('latitude', 0):.6f}",
            f"   Lon: {event_data.get('longitude', 0):.6f}",
            "",
            "---",
            "Drone Monitor Pro - Sistema de Seguridad"
        ]
        return "\n".join(lines)


# Singleton instance
notification_service = NotificationService()

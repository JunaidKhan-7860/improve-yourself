import os
from datetime import date

from app.utils.notifications import notify


def send_email_reminder(user, subject: str, body: str):
    """Placeholder for SendGrid / email reminder integration."""
    notify(user, subject, body)
    return True


def send_sms_reminder(user, message: str):
    """Placeholder for Twilio / SMS reminder integration."""
    notify(user, 'SMS Reminder', message)
    return True


def send_push_notification(user, title: str, message: str):
    """Placeholder for Firebase / push notification integration."""
    notify(user, title, message)
    return True


def maybe_send_comeback_alert(user):
    if not user or not user.last_active:
        return False
    days_missed = (date.today() - user.last_active).days
    if days_missed < 1:
        return False
    subject = 'Comeback mission ready ⚡'
    message = 'Aaj ka grind miss ho gaya? Elite creators consistency ke saath wapas aate hain. Ek comeback mission ready hai.'
    return send_push_notification(user, subject, message)

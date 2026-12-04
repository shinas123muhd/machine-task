import logging

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings

from .models import LoginNotification

logger = logging.getLogger(__name__)


@shared_task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    max_retries=3
)
def send_login_notification(self, notification_id):

    notification = LoginNotification.objects.get(
        id=notification_id
    )

    if notification.is_sent:
        return "Already sent"

    try:
        result = send_mail(
            subject="Login Notification",
            message=notification.message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[notification.email],
            fail_silently=False
        )

        if result != 1:
            raise Exception("Email sending failed")

        notification.is_sent = True
        notification.save(update_fields=['is_sent'])

        return "Email sent successfully"

    except Exception:
        logger.exception(
            "Failed to send notification ID: %s",
            notification_id
        )
        raise
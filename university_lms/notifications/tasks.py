from celery import shared_task
import logging

logger = logging.getLogger(__name__)


@shared_task
def notify_tutor_password_reset(reset_request_id):
    """Send Telegram notification to tutor about password reset request."""
    try:
        from accounts.models import PasswordResetRequest, User
        from django.conf import settings

        reset_req = PasswordResetRequest.objects.select_related('user').get(pk=reset_request_id)
        user = reset_req.user

        if not user:
            return

        tutor = None
        if hasattr(user, 'student_profile') and user.student_profile.group:
            group = user.student_profile.group
            if group.tutor and group.tutor.telegram_id:
                tutor = group.tutor

        target_telegram_id = None
        if tutor:
            target_telegram_id = tutor.telegram_id
        else:
            admins = User.objects.filter(role__in=['super_admin', 'main_admin'], telegram_id__isnull=False)
            admin = admins.first()
            if admin:
                target_telegram_id = admin.telegram_id

        if not target_telegram_id or not settings.TELEGRAM_BOT_TOKEN:
            logger.warning("No Telegram target or bot token configured")
            return

        import requests
        message = (
            f"🔐 <b>Parol tiklash so'rovi</b>\n\n"
            f"Talaba: <b>{user.get_full_name()}</b>\n"
            f"ID: <code>{user.student_id}</code>\n"
            f"Izoh: {reset_req.note}\n\n"
            f"Admin panelga o'ting va so'rovni ko'rib chiqing."
        )
        requests.post(
            f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage",
            json={'chat_id': target_telegram_id, 'text': message, 'parse_mode': 'HTML'},
            timeout=10
        )
    except Exception as e:
        logger.error(f"Failed to send Telegram notification: {e}")


@shared_task
def send_telegram_message(chat_id, message):
    """Generic task to send a Telegram message."""
    try:
        from django.conf import settings
        import requests
        if not settings.TELEGRAM_BOT_TOKEN:
            return
        requests.post(
            f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}/sendMessage",
            json={'chat_id': chat_id, 'text': message, 'parse_mode': 'HTML'},
            timeout=10
        )
    except Exception as e:
        logger.error(f"Telegram send failed: {e}")

from django.db import models
from django.utils.translation import gettext_lazy as _
from accounts.models import User


class Notification(models.Model):
    INFO = 'info'
    SUCCESS = 'success'
    WARNING = 'warning'
    DANGER = 'danger'

    TYPE_CHOICES = [
        (INFO, _('Info')),
        (SUCCESS, _('Success')),
        (WARNING, _('Warning')),
        (DANGER, _('Danger')),
    ]

    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(_('Title'), max_length=200)
    message = models.TextField(_('Message'))
    notification_type = models.CharField(_('Type'), max_length=20, choices=TYPE_CHOICES, default=INFO)
    is_read = models.BooleanField(_('Read'), default=False)
    link = models.CharField(_('Link'), max_length=500, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
        verbose_name = _('Notification')
        verbose_name_plural = _('Notifications')

    def __str__(self):
        return f"{self.recipient} - {self.title}"


def create_notification(user, title, message, notification_type='info', link=''):
    return Notification.objects.create(
        recipient=user,
        title=title,
        message=message,
        notification_type=notification_type,
        link=link,
    )

from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from accounts.models import User, Group
from courses.models import Subject
import uuid


class LiveClass(models.Model):
    SCHEDULED = 'scheduled'
    LIVE = 'live'
    ENDED = 'ended'
    CANCELLED = 'cancelled'

    STATUS_CHOICES = [
        (SCHEDULED, _('Scheduled')),
        (LIVE, _('Live')),
        (ENDED, _('Ended')),
        (CANCELLED, _('Cancelled')),
    ]

    title = models.CharField(_('Title'), max_length=300)
    description = models.TextField(_('Description'), blank=True)
    teacher = models.ForeignKey(User, on_delete=models.CASCADE, related_name='live_classes')
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, related_name='live_classes')
    groups = models.ManyToManyField(Group, related_name='live_classes')
    room_id = models.CharField(_('Room ID'), max_length=100, unique=True, default=uuid.uuid4)
    scheduled_at = models.DateTimeField(_('Scheduled at'))
    started_at = models.DateTimeField(_('Started at'), null=True, blank=True)
    ended_at = models.DateTimeField(_('Ended at'), null=True, blank=True)
    status = models.CharField(_('Status'), max_length=20, choices=STATUS_CHOICES, default=SCHEDULED)
    recording_url = models.URLField(_('Recording URL'), blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'live_classes'
        verbose_name = _('Live Class')
        verbose_name_plural = _('Live Classes')
        ordering = ['-scheduled_at']

    def __str__(self):
        return self.title

    def get_jitsi_url(self):
        from django.conf import settings
        return f"https://{settings.JITSI_DOMAIN}/{self.room_id}"

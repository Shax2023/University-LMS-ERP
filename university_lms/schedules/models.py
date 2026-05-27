from django.db import models
from django.utils.translation import gettext_lazy as _
from accounts.models import User, Group
from courses.models import Subject


class Schedule(models.Model):
    MONDAY = 1
    TUESDAY = 2
    WEDNESDAY = 3
    THURSDAY = 4
    FRIDAY = 5
    SATURDAY = 6

    DAY_CHOICES = [
        (MONDAY, _('Monday')),
        (TUESDAY, _('Tuesday')),
        (WEDNESDAY, _('Wednesday')),
        (THURSDAY, _('Thursday')),
        (FRIDAY, _('Friday')),
        (SATURDAY, _('Saturday')),
    ]

    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='schedules')
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='schedules')
    teacher = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='teaching_schedules')
    day_of_week = models.PositiveSmallIntegerField(_('Day'), choices=DAY_CHOICES)
    start_time = models.TimeField(_('Start time'))
    end_time = models.TimeField(_('End time'))
    room = models.CharField(_('Room'), max_length=50, blank=True)
    week_type = models.CharField(
        _('Week type'), max_length=10,
        choices=[('all', _('All weeks')), ('odd', _('Odd weeks')), ('even', _('Even weeks'))],
        default='all'
    )
    semester = models.PositiveSmallIntegerField(_('Semester'), default=1)
    academic_year = models.CharField(_('Academic year'), max_length=20)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'schedules'
        verbose_name = _('Schedule')
        verbose_name_plural = _('Schedules')
        ordering = ['day_of_week', 'start_time']

    def __str__(self):
        return f"{self.group} - {self.subject} ({self.get_day_of_week_display()} {self.start_time})"

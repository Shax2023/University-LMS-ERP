from django.db import models
from django.utils.translation import gettext_lazy as _
from accounts.models import User, Group, Faculty, Direction


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='student_profile')
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, related_name='students')
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name='students')
    direction = models.ForeignKey(Direction, on_delete=models.SET_NULL, null=True, related_name='students')
    passport_series = models.CharField(_('Passport Series'), max_length=10, blank=True)
    birth_date = models.DateField(_('Birth Date'), null=True, blank=True)
    address = models.TextField(_('Address'), blank=True)
    hemis_id = models.CharField(_('HEMIS ID'), max_length=50, blank=True)
    contract_number = models.CharField(_('Contract Number'), max_length=50, blank=True)
    enrollment_year = models.PositiveSmallIntegerField(_('Enrollment Year'), null=True, blank=True)
    is_active = models.BooleanField(_('Active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'students'
        verbose_name = _('Student')
        verbose_name_plural = _('Students')

    def __str__(self):
        return str(self.user)

    def get_gpa(self):
        from exams.models import ExamAttempt
        attempts = ExamAttempt.objects.filter(student=self, status='graded')
        if not attempts.exists():
            return 0
        total = sum(a.score for a in attempts)
        return round(total / attempts.count(), 2)


class Attendance(models.Model):
    PRESENT = 'present'
    ABSENT = 'absent'
    LATE = 'late'
    EXCUSED = 'excused'

    STATUS_CHOICES = [
        (PRESENT, _('Present')),
        (ABSENT, _('Absent')),
        (LATE, _('Late')),
        (EXCUSED, _('Excused')),
    ]

    student = models.ForeignKey(Student, on_delete=models.CASCADE, related_name='attendances')
    schedule = models.ForeignKey('schedules.Schedule', on_delete=models.CASCADE, related_name='attendances', null=True, blank=True)
    subject = models.ForeignKey('courses.Subject', on_delete=models.CASCADE, related_name='attendances')
    date = models.DateField(_('Date'))
    status = models.CharField(_('Status'), max_length=20, choices=STATUS_CHOICES, default=ABSENT)
    note = models.CharField(_('Note'), max_length=200, blank=True)
    marked_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='marked_attendances')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'attendance'
        verbose_name = _('Attendance')
        verbose_name_plural = _('Attendances')
        unique_together = ['student', 'subject', 'date']

from django.db import models
from django.utils.translation import gettext_lazy as _
from accounts.models import User, Group, Faculty, Direction


class Subject(models.Model):
    name_uz = models.CharField(_('Name (UZ)'), max_length=200)
    name_ru = models.CharField(_('Name (RU)'), max_length=200)
    name_en = models.CharField(_('Name (EN)'), max_length=200)
    code = models.CharField(_('Code'), max_length=20, unique=True)
    credit_hours = models.PositiveSmallIntegerField(_('Credit hours'), default=3)
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name='subjects')
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'subjects'
        verbose_name = _('Subject')
        verbose_name_plural = _('Subjects')

    def __str__(self):
        return self.name_uz


class Course(models.Model):
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE, related_name='courses')
    teacher = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='teaching_courses')
    group = models.ForeignKey(Group, on_delete=models.CASCADE, related_name='courses')
    semester = models.PositiveSmallIntegerField(_('Semester'))
    academic_year = models.CharField(_('Academic year'), max_length=20)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'courses'
        verbose_name = _('Course')
        verbose_name_plural = _('Courses')
        unique_together = ['subject', 'group', 'semester', 'academic_year']

    def __str__(self):
        return f"{self.subject} - {self.group}"


class CourseMaterial(models.Model):
    LECTURE = 'lecture'
    PRACTICE = 'practice'
    VIDEO = 'video'
    FILE = 'file'
    LINK = 'link'

    TYPE_CHOICES = [
        (LECTURE, _('Lecture')),
        (PRACTICE, _('Practice')),
        (VIDEO, _('Video')),
        (FILE, _('File')),
        (LINK, _('Link')),
    ]

    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='materials')
    title = models.CharField(_('Title'), max_length=300)
    description = models.TextField(_('Description'), blank=True)
    material_type = models.CharField(_('Type'), max_length=20, choices=TYPE_CHOICES)
    file = models.FileField(_('File'), upload_to='materials/', blank=True, null=True)
    url = models.URLField(_('URL'), blank=True)
    content = models.TextField(_('Content'), blank=True)
    order = models.PositiveSmallIntegerField(_('Order'), default=0)
    is_published = models.BooleanField(_('Published'), default=False)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'course_materials'
        ordering = ['order', '-created_at']
        verbose_name = _('Course Material')

    def __str__(self):
        return self.title


class CourseEnrollment(models.Model):
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='enrollments')
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='enrollments')
    enrolled_at = models.DateTimeField(auto_now_add=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'course_enrollments'
        unique_together = ['course', 'student']

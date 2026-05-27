from django.db import models
from django.utils.translation import gettext_lazy as _
from accounts.models import User, Faculty


class Teacher(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='teacher_profile')
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name='teachers')
    academic_degree = models.CharField(_('Academic degree'), max_length=100, blank=True)
    specialization = models.CharField(_('Specialization'), max_length=200, blank=True)
    bio = models.TextField(_('Bio'), blank=True)
    is_active = models.BooleanField(_('Active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'teachers'
        verbose_name = _('Teacher')
        verbose_name_plural = _('Teachers')

    def __str__(self):
        return str(self.user)

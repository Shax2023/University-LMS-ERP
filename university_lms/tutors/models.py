from django.db import models
from django.utils.translation import gettext_lazy as _
from accounts.models import User, Group, Faculty


class Tutor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='tutor_profile')
    faculty = models.ForeignKey(Faculty, on_delete=models.SET_NULL, null=True, related_name='tutors')
    groups = models.ManyToManyField(Group, blank=True, related_name='tutors')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'tutors'
        verbose_name = _('Tutor')
        verbose_name_plural = _('Tutors')

    def __str__(self):
        return str(self.user)

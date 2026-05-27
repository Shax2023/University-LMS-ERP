from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone


class UserManager(BaseUserManager):
    def create_user(self, student_id, password=None, **extra_fields):
        if not student_id:
            raise ValueError(_('Student ID is required'))
        user = self.model(student_id=student_id, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, student_id, password=None, **extra_fields):
        extra_fields.setdefault('role', User.SUPER_ADMIN)
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(student_id, password, **extra_fields)


class User(AbstractBaseUser, PermissionsMixin):
    SUPER_ADMIN = 'super_admin'
    MAIN_ADMIN = 'main_admin'
    TUTOR = 'tutor'
    TEACHER = 'teacher'
    STUDENT = 'student'

    ROLE_CHOICES = [
        (SUPER_ADMIN, _('Super Admin')),
        (MAIN_ADMIN, _('Main Admin')),
        (TUTOR, _('Tutor')),
        (TEACHER, _('Teacher')),
        (STUDENT, _('Student')),
    ]

    student_id = models.CharField(_('Student ID'), max_length=50, unique=True)
    first_name = models.CharField(_('First name'), max_length=100)
    last_name = models.CharField(_('Last name'), max_length=100)
    middle_name = models.CharField(_('Middle name'), max_length=100, blank=True)
    email = models.EmailField(_('Email'), blank=True)
    phone = models.CharField(_('Phone'), max_length=20, blank=True)
    role = models.CharField(_('Role'), max_length=20, choices=ROLE_CHOICES, default=STUDENT)
    avatar = models.ImageField(_('Avatar'), upload_to='avatars/', blank=True, null=True)
    is_active = models.BooleanField(_('Active'), default=True)
    is_staff = models.BooleanField(_('Staff'), default=False)
    date_joined = models.DateTimeField(_('Date joined'), default=timezone.now)
    last_login_ip = models.GenericIPAddressField(_('Last login IP'), null=True, blank=True)
    telegram_id = models.BigIntegerField(_('Telegram ID'), null=True, blank=True, unique=True)
    telegram_username = models.CharField(_('Telegram username'), max_length=100, blank=True)

    objects = UserManager()

    USERNAME_FIELD = 'student_id'
    REQUIRED_FIELDS = ['first_name', 'last_name']

    class Meta:
        db_table = 'users'
        verbose_name = _('User')
        verbose_name_plural = _('Users')

    def __str__(self):
        return f"{self.get_full_name()} ({self.student_id})"

    def get_full_name(self):
        return f"{self.last_name} {self.first_name} {self.middle_name}".strip()

    def get_short_name(self):
        return f"{self.last_name} {self.first_name}".strip()

    @property
    def is_super_admin(self):
        return self.role == self.SUPER_ADMIN

    @property
    def is_main_admin(self):
        return self.role == self.MAIN_ADMIN

    @property
    def is_tutor(self):
        return self.role == self.TUTOR

    @property
    def is_teacher(self):
        return self.role == self.TEACHER

    @property
    def is_student(self):
        return self.role == self.STUDENT

    @property
    def is_admin_role(self):
        return self.role in [self.SUPER_ADMIN, self.MAIN_ADMIN]


class Faculty(models.Model):
    name_uz = models.CharField(_('Name (UZ)'), max_length=200)
    name_ru = models.CharField(_('Name (RU)'), max_length=200)
    name_en = models.CharField(_('Name (EN)'), max_length=200)
    code = models.CharField(_('Code'), max_length=20, unique=True)
    dean = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='dean_of_faculties', verbose_name=_('Dean'))
    is_active = models.BooleanField(_('Active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'faculties'
        verbose_name = _('Faculty')
        verbose_name_plural = _('Faculties')

    def __str__(self):
        return self.name_uz


class Direction(models.Model):
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='directions')
    name_uz = models.CharField(_('Name (UZ)'), max_length=200)
    name_ru = models.CharField(_('Name (RU)'), max_length=200)
    name_en = models.CharField(_('Name (EN)'), max_length=200)
    code = models.CharField(_('Code'), max_length=20)
    is_active = models.BooleanField(default=True)

    class Meta:
        db_table = 'directions'
        verbose_name = _('Direction')
        verbose_name_plural = _('Directions')

    def __str__(self):
        return f"{self.faculty.code} - {self.name_uz}"


class Group(models.Model):
    DAYTIME = 'daytime'
    EVENING = 'evening'
    DISTANCE = 'distance'

    EDUCATION_TYPE_CHOICES = [
        (DAYTIME, _('Kunduzgi')),
        (EVENING, _('Kechki')),
        (DISTANCE, _('Masofaviy')),
    ]

    name = models.CharField(_('Group name'), max_length=50)
    faculty = models.ForeignKey(Faculty, on_delete=models.CASCADE, related_name='groups')
    direction = models.ForeignKey(Direction, on_delete=models.CASCADE, related_name='groups')
    education_type = models.CharField(_('Education type'), max_length=20, choices=EDUCATION_TYPE_CHOICES)
    year = models.PositiveSmallIntegerField(_('Year'))
    tutor = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                               related_name='tutor_groups', verbose_name=_('Tutor'))
    is_active = models.BooleanField(_('Active'), default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'groups'
        verbose_name = _('Group')
        verbose_name_plural = _('Groups')
        unique_together = ['name', 'faculty', 'year']

    def __str__(self):
        return f"{self.name} ({self.get_education_type_display()})"


class AdminPermission(models.Model):
    admin = models.ForeignKey(User, on_delete=models.CASCADE, related_name='admin_permissions')
    faculties = models.ManyToManyField(Faculty, blank=True)
    directions = models.ManyToManyField(Direction, blank=True)
    groups = models.ManyToManyField(Group, blank=True)
    education_types = models.JSONField(default=list, blank=True)

    class Meta:
        db_table = 'admin_permissions'


class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='audit_logs')
    action = models.CharField(_('Action'), max_length=200)
    model_name = models.CharField(_('Model'), max_length=100, blank=True)
    object_id = models.CharField(_('Object ID'), max_length=50, blank=True)
    object_repr = models.CharField(_('Object'), max_length=200, blank=True)
    changes = models.JSONField(_('Changes'), default=dict, blank=True)
    ip_address = models.GenericIPAddressField(_('IP Address'), null=True, blank=True)
    user_agent = models.TextField(_('User Agent'), blank=True)
    timestamp = models.DateTimeField(_('Timestamp'), auto_now_add=True)

    class Meta:
        db_table = 'audit_logs'
        ordering = ['-timestamp']
        verbose_name = _('Audit Log')
        verbose_name_plural = _('Audit Logs')

    def __str__(self):
        return f"{self.user} - {self.action} at {self.timestamp}"


class LoginHistory(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='login_history')
    ip_address = models.GenericIPAddressField(_('IP Address'), null=True, blank=True)
    user_agent = models.TextField(_('User Agent'), blank=True)
    status = models.CharField(_('Status'), max_length=20, default='success')
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'login_history'
        ordering = ['-timestamp']


class PasswordResetRequest(models.Model):
    PENDING = 'pending'
    APPROVED = 'approved'
    REJECTED = 'rejected'

    STATUS_CHOICES = [
        (PENDING, _('Pending')),
        (APPROVED, _('Approved')),
        (REJECTED, _('Rejected')),
    ]

    student_id = models.CharField(_('Student ID'), max_length=50)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True,
                              related_name='password_reset_requests')
    note = models.TextField(_('Note'))
    screenshot = models.ImageField(_('Screenshot'), upload_to='password_resets/')
    status = models.CharField(_('Status'), max_length=20, choices=STATUS_CHOICES, default=PENDING)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='resolved_resets')
    resolved_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = 'password_reset_requests'
        ordering = ['-created_at']

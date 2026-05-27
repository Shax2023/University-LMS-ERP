from django.db import models
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from accounts.models import User, Group
from courses.models import Course, Subject


class Test(models.Model):
    PRACTICE = 'practice'
    EXAM = 'exam'
    MIDTERM = 'midterm'
    FINAL = 'final'

    MODE_CHOICES = [
        (PRACTICE, _('Practice')),
        (EXAM, _('Exam')),
        (MIDTERM, _('Midterm')),
        (FINAL, _('Final')),
    ]

    title = models.CharField(_('Title'), max_length=300)
    description = models.TextField(_('Description'), blank=True)
    course = models.ForeignKey(Course, on_delete=models.CASCADE, related_name='tests', null=True, blank=True)
    subject = models.ForeignKey(Subject, on_delete=models.SET_NULL, null=True, related_name='tests')
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True, related_name='tests')
    mode = models.CharField(_('Mode'), max_length=20, choices=MODE_CHOICES, default=PRACTICE)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_tests')
    duration_minutes = models.PositiveSmallIntegerField(_('Duration (min)'), default=60)
    max_attempts = models.PositiveSmallIntegerField(_('Max attempts'), default=1)
    passing_score = models.PositiveSmallIntegerField(_('Passing score %'), default=60)
    randomize_questions = models.BooleanField(_('Randomize questions'), default=True)
    randomize_answers = models.BooleanField(_('Randomize answers'), default=True)
    show_results = models.BooleanField(_('Show results after submit'), default=True)
    is_published = models.BooleanField(_('Published'), default=False)
    start_time = models.DateTimeField(_('Start time'), null=True, blank=True)
    end_time = models.DateTimeField(_('End time'), null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'tests'
        verbose_name = _('Test')
        verbose_name_plural = _('Tests')
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    @property
    def question_count(self):
        return self.questions.count()

    def is_available(self):
        now = timezone.now()
        if self.start_time and now < self.start_time:
            return False
        if self.end_time and now > self.end_time:
            return False
        return self.is_published


class Question(models.Model):
    MULTIPLE_CHOICE = 'multiple_choice'
    MULTIPLE_SELECT = 'multiple_select'
    TEXT = 'text'
    FORMULA = 'formula'
    FILE_UPLOAD = 'file_upload'

    TYPE_CHOICES = [
        (MULTIPLE_CHOICE, _('Multiple choice')),
        (MULTIPLE_SELECT, _('Multiple select')),
        (TEXT, _('Text answer')),
        (FORMULA, _('Formula answer')),
        (FILE_UPLOAD, _('File upload')),
    ]

    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField(_('Question text'))
    question_type = models.CharField(_('Type'), max_length=20, choices=TYPE_CHOICES)
    points = models.PositiveSmallIntegerField(_('Points'), default=1)
    explanation = models.TextField(_('Explanation'), blank=True)
    order = models.PositiveSmallIntegerField(_('Order'), default=0)
    correct_formula = models.TextField(_('Correct formula'), blank=True)

    class Meta:
        db_table = 'questions'
        ordering = ['order']

    def __str__(self):
        return f"Q{self.order}: {self.text[:60]}"


class Answer(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='answers')
    text = models.TextField(_('Answer text'))
    is_correct = models.BooleanField(_('Is correct'), default=False)
    order = models.PositiveSmallIntegerField(_('Order'), default=0)

    class Meta:
        db_table = 'answers'
        ordering = ['order']

    def __str__(self):
        return f"{'✓' if self.is_correct else '✗'} {self.text[:60]}"


class ExamAttempt(models.Model):
    IN_PROGRESS = 'in_progress'
    SUBMITTED = 'submitted'
    GRADED = 'graded'
    EXPIRED = 'expired'

    STATUS_CHOICES = [
        (IN_PROGRESS, _('In progress')),
        (SUBMITTED, _('Submitted')),
        (GRADED, _('Graded')),
        (EXPIRED, _('Expired')),
    ]

    test = models.ForeignKey(Test, on_delete=models.CASCADE, related_name='attempts')
    student = models.ForeignKey('students.Student', on_delete=models.CASCADE, related_name='attempts')
    status = models.CharField(_('Status'), max_length=20, choices=STATUS_CHOICES, default=IN_PROGRESS)
    score = models.FloatField(_('Score'), default=0)
    max_score = models.FloatField(_('Max score'), default=0)
    percentage = models.FloatField(_('Percentage'), default=0)
    started_at = models.DateTimeField(auto_now_add=True)
    submitted_at = models.DateTimeField(null=True, blank=True)
    time_spent_seconds = models.PositiveIntegerField(default=0)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    class Meta:
        db_table = 'exam_attempts'
        ordering = ['-started_at']

    def __str__(self):
        return f"{self.student} - {self.test} ({self.percentage:.1f}%)"

    @property
    def is_passed(self):
        return self.percentage >= self.test.passing_score


class StudentAnswer(models.Model):
    attempt = models.ForeignKey(ExamAttempt, on_delete=models.CASCADE, related_name='student_answers')
    question = models.ForeignKey(Question, on_delete=models.CASCADE)
    selected_answers = models.ManyToManyField(Answer, blank=True)
    text_answer = models.TextField(_('Text answer'), blank=True)
    file_answer = models.FileField(_('File answer'), upload_to='exam_answers/', blank=True, null=True)
    is_correct = models.BooleanField(null=True, blank=True)
    points_earned = models.FloatField(default=0)
    answered_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'student_answers'
        unique_together = ['attempt', 'question']

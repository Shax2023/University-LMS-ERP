from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.contrib import messages
from django.http import JsonResponse
from django.db.models import Avg, Count
import json
import random
from .models import Test, Question, Answer, ExamAttempt, StudentAnswer
from accounts.middleware import log_action, get_client_ip


@login_required
def test_list(request):
    user = request.user
    if user.is_student:
        student = getattr(user, 'student_profile', None)
        if student and student.group:
            tests = Test.objects.filter(
                group=student.group, is_published=True
            ).select_related('subject', 'created_by')
        else:
            tests = Test.objects.none()
    elif user.is_teacher:
        tests = Test.objects.filter(created_by=user).select_related('subject', 'group')
    else:
        tests = Test.objects.all().select_related('subject', 'group', 'created_by')
    return render(request, 'exams/test_list.html', {'tests': tests})


@login_required
def test_detail(request, pk):
    test = get_object_or_404(Test, pk=pk)
    user = request.user
    context = {'test': test}
    if user.is_student:
        student = getattr(user, 'student_profile', None)
        if student:
            attempts = ExamAttempt.objects.filter(test=test, student=student).order_by('-started_at')
            context['attempts'] = attempts
            context['can_attempt'] = (
                test.is_available() and
                (test.mode == Test.PRACTICE or attempts.count() < test.max_attempts)
            )
    return render(request, 'exams/test_detail.html', context)


@login_required
def test_create(request):
    if request.user.role not in ['teacher', 'super_admin', 'main_admin']:
        return redirect('exams:list')
    if request.method == 'POST':
        from .forms import TestForm
        form = TestForm(request.POST)
        if form.is_valid():
            test = form.save(commit=False)
            test.created_by = request.user
            test.save()
            messages.success(request, _('Test created'))
            log_action(request.user, 'CREATE_TEST', 'Test', str(test.pk), str(test), request=request)
            return redirect('exams:question_list', pk=test.pk)
    else:
        from .forms import TestForm
        form = TestForm()
    return render(request, 'exams/test_form.html', {'form': form})


@login_required
def question_list(request, pk):
    test = get_object_or_404(Test, pk=pk)
    if request.user.role not in ['teacher', 'super_admin', 'main_admin']:
        return redirect('exams:list')
    questions = test.questions.prefetch_related('answers').all()
    return render(request, 'exams/question_list.html', {'test': test, 'questions': questions})


@login_required
def question_create(request, test_pk):
    test = get_object_or_404(Test, pk=test_pk)
    if request.user.role not in ['teacher', 'super_admin', 'main_admin']:
        return redirect('exams:list')
    if request.method == 'POST':
        from .forms import QuestionForm
        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.test = test
            question.save()
            answers_data = request.POST.getlist('answer_text')
            correct_data = request.POST.getlist('answer_correct')
            for i, text in enumerate(answers_data):
                if text.strip():
                    Answer.objects.create(
                        question=question,
                        text=text.strip(),
                        is_correct=str(i) in correct_data,
                        order=i
                    )
            messages.success(request, _('Question added'))
            return redirect('exams:question_list', pk=test_pk)
    else:
        from .forms import QuestionForm
        form = QuestionForm()
    return render(request, 'exams/question_form.html', {'form': form, 'test': test})


@login_required
def start_attempt(request, test_pk):
    test = get_object_or_404(Test, pk=test_pk, is_published=True)
    user = request.user
    if not user.is_student:
        return redirect('exams:list')
    student = getattr(user, 'student_profile', None)
    if not student:
        return redirect('exams:list')

    if not test.is_available():
        messages.error(request, _('This test is not available'))
        return redirect('exams:detail', pk=test_pk)

    existing = ExamAttempt.objects.filter(test=test, student=student, status=ExamAttempt.IN_PROGRESS).first()
    if existing:
        return redirect('exams:take', pk=existing.pk)

    attempts_count = ExamAttempt.objects.filter(test=test, student=student).count()
    if test.mode != Test.PRACTICE and attempts_count >= test.max_attempts:
        messages.error(request, _('You have used all your attempts'))
        return redirect('exams:detail', pk=test_pk)

    attempt = ExamAttempt.objects.create(
        test=test,
        student=student,
        ip_address=get_client_ip(request),
        max_score=sum(q.points for q in test.questions.all()),
    )
    log_action(user, 'START_EXAM', 'ExamAttempt', str(attempt.pk), str(attempt), request=request)
    return redirect('exams:take', pk=attempt.pk)


@login_required
def take_exam(request, pk):
    attempt = get_object_or_404(ExamAttempt, pk=pk)
    user = request.user
    if not user.is_student or not hasattr(user, 'student_profile'):
        return redirect('exams:list')
    if user.student_profile != attempt.student:
        return redirect('exams:list')
    if attempt.status != ExamAttempt.IN_PROGRESS:
        return redirect('exams:result', pk=pk)

    questions = list(attempt.test.questions.prefetch_related('answers').all())
    if attempt.test.randomize_questions:
        random.shuffle(questions)

    for q in questions:
        answers = list(q.answers.all())
        if attempt.test.randomize_answers:
            random.shuffle(answers)
        q.shuffled_answers = answers

    time_limit = attempt.test.duration_minutes * 60
    elapsed = int((timezone.now() - attempt.started_at).total_seconds())
    remaining = max(0, time_limit - elapsed)

    return render(request, 'exams/take_exam.html', {
        'attempt': attempt,
        'questions': questions,
        'remaining_seconds': remaining,
    })


@login_required
def save_answer(request, attempt_pk):
    if request.method != 'POST':
        return JsonResponse({'error': 'POST required'}, status=405)
    attempt = get_object_or_404(ExamAttempt, pk=attempt_pk)
    if not hasattr(request.user, 'student_profile') or request.user.student_profile != attempt.student:
        return JsonResponse({'error': 'Forbidden'}, status=403)
    if attempt.status != ExamAttempt.IN_PROGRESS:
        return JsonResponse({'error': 'Attempt already submitted'}, status=400)

    data = json.loads(request.body)
    question = get_object_or_404(Question, pk=data['question_id'])
    sa, _ = StudentAnswer.objects.get_or_create(attempt=attempt, question=question)

    if question.question_type in [Question.MULTIPLE_CHOICE, Question.MULTIPLE_SELECT]:
        answer_ids = data.get('answer_ids', [])
        sa.selected_answers.set(Answer.objects.filter(pk__in=answer_ids))
    elif question.question_type == Question.TEXT:
        sa.text_answer = data.get('text', '')
    sa.save()
    return JsonResponse({'success': True})


@login_required
def submit_exam(request, pk):
    attempt = get_object_or_404(ExamAttempt, pk=pk)
    if not hasattr(request.user, 'student_profile') or request.user.student_profile != attempt.student:
        return redirect('exams:list')
    if attempt.status != ExamAttempt.IN_PROGRESS:
        return redirect('exams:result', pk=pk)

    score = 0
    max_score = 0
    for sa in attempt.student_answers.prefetch_related('selected_answers', 'question__answers').all():
        q = sa.question
        max_score += q.points
        if q.question_type == Question.MULTIPLE_CHOICE:
            correct = set(q.answers.filter(is_correct=True).values_list('id', flat=True))
            selected = set(sa.selected_answers.values_list('id', flat=True))
            if correct == selected:
                sa.is_correct = True
                sa.points_earned = q.points
                score += q.points
            else:
                sa.is_correct = False
        elif q.question_type == Question.MULTIPLE_SELECT:
            correct = set(q.answers.filter(is_correct=True).values_list('id', flat=True))
            selected = set(sa.selected_answers.values_list('id', flat=True))
            if correct == selected:
                sa.is_correct = True
                sa.points_earned = q.points
                score += q.points
        elif q.question_type == Question.FORMULA and q.correct_formula and sa.text_answer:
            from .utils import check_formula_equivalence
            if check_formula_equivalence(q.correct_formula, sa.text_answer):
                sa.is_correct = True
                sa.points_earned = q.points
                score += q.points
        sa.save()

    elapsed = int((timezone.now() - attempt.started_at).total_seconds())
    attempt.score = score
    attempt.max_score = max_score if max_score > 0 else attempt.max_score
    attempt.percentage = (score / attempt.max_score * 100) if attempt.max_score > 0 else 0
    attempt.status = ExamAttempt.GRADED
    attempt.submitted_at = timezone.now()
    attempt.time_spent_seconds = elapsed
    attempt.save()

    log_action(request.user, 'SUBMIT_EXAM', 'ExamAttempt', str(attempt.pk), str(attempt), request=request)
    return redirect('exams:result', pk=pk)


@login_required
def exam_result(request, pk):
    attempt = get_object_or_404(ExamAttempt, pk=pk)
    if request.user.is_student:
        if not hasattr(request.user, 'student_profile') or request.user.student_profile != attempt.student:
            return redirect('exams:list')
    student_answers = attempt.student_answers.prefetch_related('selected_answers', 'question__answers').all()
    return render(request, 'exams/result.html', {
        'attempt': attempt,
        'student_answers': student_answers,
    })


@login_required
def test_import(request):
    if request.user.role not in ['teacher', 'super_admin', 'main_admin']:
        return redirect('exams:list')
    if request.method == 'POST':
        from .import_utils import import_questions
        test_pk = request.POST.get('test_id')
        test = get_object_or_404(Test, pk=test_pk)
        file = request.FILES.get('file')
        if file:
            count = import_questions(test, file)
            messages.success(request, _(f'{count} questions imported'))
        return redirect('exams:question_list', pk=test_pk)
    tests = Test.objects.filter(created_by=request.user)
    return render(request, 'exams/import.html', {'tests': tests})

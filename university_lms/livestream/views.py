from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.contrib import messages
from .models import LiveClass
from accounts.middleware import log_action


@login_required
def class_list(request):
    user = request.user
    if user.is_student:
        student = getattr(user, 'student_profile', None)
        if student and student.group:
            classes = LiveClass.objects.filter(groups=student.group).select_related('teacher', 'subject')
        else:
            classes = LiveClass.objects.none()
    elif user.is_teacher:
        classes = LiveClass.objects.filter(teacher=user).select_related('subject')
    else:
        classes = LiveClass.objects.all().select_related('teacher', 'subject')
    return render(request, 'livestream/list.html', {'classes': classes})


@login_required
def class_create(request):
    if request.user.role not in ['teacher', 'super_admin', 'main_admin']:
        return redirect('livestream:list')
    if request.method == 'POST':
        from .forms import LiveClassForm
        form = LiveClassForm(request.POST)
        if form.is_valid():
            live = form.save(commit=False)
            live.teacher = request.user
            live.save()
            form.save_m2m()
            messages.success(request, _('Live class created'))
            log_action(request.user, 'CREATE_LIVE_CLASS', request=request)
            return redirect('livestream:list')
    else:
        from .forms import LiveClassForm
        form = LiveClassForm()
    return render(request, 'livestream/form.html', {'form': form})


@login_required
def class_join(request, pk):
    live = get_object_or_404(LiveClass, pk=pk)
    user = request.user

    if live.status == LiveClass.SCHEDULED and user == live.teacher:
        live.status = LiveClass.LIVE
        live.started_at = timezone.now()
        live.save()

    jitsi_url = live.get_jitsi_url()
    display_name = user.get_full_name()
    return render(request, 'livestream/join.html', {
        'live': live,
        'jitsi_url': jitsi_url,
        'display_name': display_name,
    })


@login_required
def class_end(request, pk):
    live = get_object_or_404(LiveClass, pk=pk)
    if request.user != live.teacher and not request.user.is_admin_role:
        return redirect('livestream:list')
    live.status = LiveClass.ENDED
    live.ended_at = timezone.now()
    live.save()
    messages.success(request, _('Live class ended'))
    return redirect('livestream:list')

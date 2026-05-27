from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext_lazy as _
from django.contrib import messages
from accounts.models import User
from .models import Teacher
from accounts.middleware import log_action


@login_required
def teacher_list(request):
    if request.user.role not in ['super_admin', 'main_admin']:
        return redirect('dashboard:index')
    teachers = Teacher.objects.select_related('user', 'faculty').filter(is_active=True)
    return render(request, 'teachers/list.html', {'teachers': teachers})


@login_required
def teacher_detail(request, pk):
    teacher = get_object_or_404(Teacher, pk=pk)
    return render(request, 'teachers/detail.html', {'teacher': teacher})


@login_required
def teacher_create(request):
    if request.user.role not in ['super_admin', 'main_admin']:
        return redirect('dashboard:index')
    if request.method == 'POST':
        from .forms import TeacherCreateForm
        form = TeacherCreateForm(request.POST)
        if form.is_valid():
            teacher = form.save()
            messages.success(request, _('Teacher created'))
            log_action(request.user, 'CREATE_TEACHER', request=request)
            return redirect('teachers:list')
    else:
        from .forms import TeacherCreateForm
        form = TeacherCreateForm()
    return render(request, 'teachers/create.html', {'form': form})

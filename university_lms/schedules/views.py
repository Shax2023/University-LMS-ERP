from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.utils.translation import gettext_lazy as _
from django.contrib import messages
from .models import Schedule
from accounts.models import Group


@login_required
def schedule_list(request):
    user = request.user
    if user.is_student:
        student = getattr(user, 'student_profile', None)
        if student and student.group:
            schedules = Schedule.objects.filter(
                group=student.group, is_active=True
            ).select_related('subject', 'teacher')
        else:
            schedules = Schedule.objects.none()
    elif user.is_teacher:
        schedules = Schedule.objects.filter(teacher=user, is_active=True).select_related('subject', 'group')
    elif user.is_tutor:
        tutor = getattr(user, 'tutor_profile', None)
        if tutor:
            schedules = Schedule.objects.filter(
                group__in=tutor.groups.all(), is_active=True
            ).select_related('subject', 'teacher', 'group')
        else:
            schedules = Schedule.objects.none()
    else:
        group_id = request.GET.get('group')
        if group_id:
            schedules = Schedule.objects.filter(group_id=group_id, is_active=True).select_related('subject', 'teacher', 'group')
        else:
            schedules = Schedule.objects.filter(is_active=True).select_related('subject', 'teacher', 'group')

    by_day = {}
    for s in schedules:
        by_day.setdefault(s.day_of_week, []).append(s)

    groups = Group.objects.filter(is_active=True)
    return render(request, 'schedules/list.html', {
        'by_day': sorted(by_day.items()),
        'groups': groups,
        'schedules': schedules,
    })


@login_required
def schedule_create(request):
    if request.user.role not in ['super_admin', 'main_admin', 'tutor']:
        return redirect('schedules:list')
    if request.method == 'POST':
        from .forms import ScheduleForm
        form = ScheduleForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _('Schedule created'))
            return redirect('schedules:list')
    else:
        from .forms import ScheduleForm
        form = ScheduleForm()
    return render(request, 'schedules/form.html', {'form': form})


@login_required
def schedule_delete(request, pk):
    schedule = get_object_or_404(Schedule, pk=pk)
    if request.user.role not in ['super_admin', 'main_admin', 'tutor']:
        return redirect('schedules:list')
    schedule.is_active = False
    schedule.save()
    messages.success(request, _('Schedule deleted'))
    return redirect('schedules:list')

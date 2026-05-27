from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from .models import Tutor
from accounts.middleware import log_action


@login_required
def tutor_list(request):
    if request.user.role not in ['super_admin', 'main_admin']:
        return redirect('dashboard:index')
    tutors = Tutor.objects.select_related('user', 'faculty').filter(is_active=True)
    return render(request, 'tutors/list.html', {'tutors': tutors})


@login_required
def tutor_detail(request, pk):
    tutor = get_object_or_404(Tutor, pk=pk)
    return render(request, 'tutors/detail.html', {'tutor': tutor})


@login_required
def tutor_create(request):
    if request.user.role not in ['super_admin', 'main_admin']:
        return redirect('dashboard:index')
    if request.method == 'POST':
        from .forms import TutorCreateForm
        form = TutorCreateForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, _('Tutor created'))
            return redirect('tutors:list')
    else:
        from .forms import TutorCreateForm
        form = TutorCreateForm()
    return render(request, 'tutors/create.html', {'form': form})

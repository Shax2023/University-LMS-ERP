from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils.translation import gettext_lazy as _
from django.utils import timezone
from django.http import JsonResponse
from .models import User, PasswordResetRequest, LoginHistory
from .forms import LoginForm, PasswordChangeForm, PasswordResetRequestForm, UserProfileForm
from .middleware import log_action, get_client_ip
from notifications.tasks import notify_tutor_password_reset


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard:index')

    form = LoginForm(request.POST or None)
    error = None

    if request.method == 'POST' and form.is_valid():
        student_id = form.cleaned_data['student_id']
        password = form.cleaned_data['password']
        remember_me = form.cleaned_data.get('remember_me', False)

        user = authenticate(request, username=student_id, password=password)
        if user and user.is_active:
            login(request, user)
            if not remember_me:
                request.session.set_expiry(0)
            user.last_login_ip = get_client_ip(request)
            user.save(update_fields=['last_login_ip'])
            LoginHistory.objects.create(
                user=user,
                ip_address=get_client_ip(request),
                user_agent=request.META.get('HTTP_USER_AGENT', ''),
                status='success'
            )
            log_action(user, 'LOGIN', request=request)
            return redirect('dashboard:index')
        else:
            error = _('Invalid student ID or password')
            try:
                bad_user = User.objects.get(student_id=student_id)
                LoginHistory.objects.create(
                    user=bad_user,
                    ip_address=get_client_ip(request),
                    user_agent=request.META.get('HTTP_USER_AGENT', ''),
                    status='failed'
                )
            except User.DoesNotExist:
                pass

    return render(request, 'accounts/login.html', {'form': form, 'error': error})


def logout_view(request):
    if request.user.is_authenticated:
        log_action(request.user, 'LOGOUT', request=request)
    logout(request)
    return redirect('accounts:login')


@login_required
def change_password(request):
    form = PasswordChangeForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        if not request.user.check_password(form.cleaned_data['old_password']):
            messages.error(request, _('Current password is incorrect'))
        else:
            request.user.set_password(form.cleaned_data['new_password'])
            request.user.save()
            messages.success(request, _('Password changed successfully'))
            log_action(request.user, 'PASSWORD_CHANGE', request=request)
            return redirect('accounts:login')
    return render(request, 'accounts/change_password.html', {'form': form})


def password_reset_request(request):
    form = PasswordResetRequestForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        reset_req = form.save(commit=False)
        try:
            user = User.objects.get(student_id=reset_req.student_id)
            reset_req.user = user
        except User.DoesNotExist:
            messages.error(request, _('No user found with this Student ID'))
            return render(request, 'accounts/password_reset_request.html', {'form': form})
        reset_req.save()
        try:
            notify_tutor_password_reset.delay(reset_req.id)
        except Exception:
            pass
        messages.success(request, _('Your request has been submitted. A tutor will contact you.'))
        return redirect('accounts:login')
    return render(request, 'accounts/password_reset_request.html', {'form': form})


@login_required
def profile(request):
    form = UserProfileForm(request.POST or None, request.FILES or None, instance=request.user)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, _('Profile updated successfully'))
        log_action(request.user, 'PROFILE_UPDATE', request=request)
        return redirect('accounts:profile')
    return render(request, 'accounts/profile.html', {'form': form})


@login_required
def login_history(request):
    history = LoginHistory.objects.filter(user=request.user).order_by('-timestamp')[:50]
    return render(request, 'accounts/login_history.html', {'history': history})

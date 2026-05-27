from django import forms
from django.utils.translation import gettext_lazy as _
from accounts.models import User, Faculty
from .models import Teacher


class TeacherCreateForm(forms.Form):
    student_id = forms.CharField(label=_('Staff ID'), widget=forms.TextInput(attrs={'class': 'form-control'}))
    first_name = forms.CharField(label=_('First name'), widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(label=_('Last name'), widget=forms.TextInput(attrs={'class': 'form-control'}))
    middle_name = forms.CharField(required=False, label=_('Middle name'), widget=forms.TextInput(attrs={'class': 'form-control'}))
    email = forms.EmailField(required=False, widget=forms.EmailInput(attrs={'class': 'form-control'}))
    faculty = forms.ModelChoiceField(queryset=Faculty.objects.all(), widget=forms.Select(attrs={'class': 'form-select'}))
    academic_degree = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    password = forms.CharField(label=_('Password'), widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    def save(self):
        data = self.cleaned_data
        user = User.objects.create_user(
            student_id=data['student_id'],
            password=data['password'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            middle_name=data.get('middle_name', ''),
            email=data.get('email', ''),
            role=User.TEACHER,
        )
        Teacher.objects.create(
            user=user,
            faculty=data['faculty'],
            academic_degree=data.get('academic_degree', ''),
        )
        return user

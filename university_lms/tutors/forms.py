from django import forms
from django.utils.translation import gettext_lazy as _
from accounts.models import User, Group, Faculty
from .models import Tutor


class TutorCreateForm(forms.Form):
    student_id = forms.CharField(label=_('Staff ID'), widget=forms.TextInput(attrs={'class': 'form-control'}))
    first_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control'}))
    middle_name = forms.CharField(required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    faculty = forms.ModelChoiceField(queryset=Faculty.objects.all(), widget=forms.Select(attrs={'class': 'form-select'}))
    groups = forms.ModelMultipleChoiceField(queryset=Group.objects.filter(is_active=True), required=False, widget=forms.SelectMultiple(attrs={'class': 'form-select'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}))

    def save(self):
        data = self.cleaned_data
        user = User.objects.create_user(
            student_id=data['student_id'],
            password=data['password'],
            first_name=data['first_name'],
            last_name=data['last_name'],
            middle_name=data.get('middle_name', ''),
            role=User.TUTOR,
        )
        tutor = Tutor.objects.create(user=user, faculty=data['faculty'])
        if data.get('groups'):
            tutor.groups.set(data['groups'])
        return user

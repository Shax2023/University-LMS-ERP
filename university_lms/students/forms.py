from django import forms
from django.utils.translation import gettext_lazy as _
from accounts.models import User, Group, Faculty, Direction
from .models import Student


class StudentCreateForm(forms.Form):
    student_id = forms.CharField(label=_('Student ID'), widget=forms.TextInput(attrs={'class': 'form-control'}))
    first_name = forms.CharField(label=_('First name'), widget=forms.TextInput(attrs={'class': 'form-control'}))
    last_name = forms.CharField(label=_('Last name'), widget=forms.TextInput(attrs={'class': 'form-control'}))
    middle_name = forms.CharField(label=_('Middle name'), required=False, widget=forms.TextInput(attrs={'class': 'form-control'}))
    passport_series = forms.CharField(label=_('Passport series'), widget=forms.TextInput(attrs={'class': 'form-control'}))
    group = forms.ModelChoiceField(queryset=Group.objects.filter(is_active=True), label=_('Group'), widget=forms.Select(attrs={'class': 'form-select'}))
    faculty = forms.ModelChoiceField(queryset=Faculty.objects.filter(is_active=True), label=_('Faculty'), widget=forms.Select(attrs={'class': 'form-select'}))
    email = forms.EmailField(required=False, label=_('Email'), widget=forms.EmailInput(attrs={'class': 'form-control'}))

    def save(self):
        data = self.cleaned_data
        password = data['passport_series']
        user = User.objects.create_user(
            student_id=data['student_id'],
            password=password,
            first_name=data['first_name'],
            last_name=data['last_name'],
            middle_name=data.get('middle_name', ''),
            email=data.get('email', ''),
            role=User.STUDENT,
        )
        Student.objects.create(
            user=user,
            group=data['group'],
            faculty=data['faculty'],
            passport_series=data['passport_series'],
        )
        return user


class StudentEditForm(forms.ModelForm):
    class Meta:
        model = Student
        fields = ['group', 'faculty', 'direction', 'passport_series', 'birth_date', 'address', 'hemis_id']
        widgets = {
            'group': forms.Select(attrs={'class': 'form-select'}),
            'faculty': forms.Select(attrs={'class': 'form-select'}),
            'direction': forms.Select(attrs={'class': 'form-select'}),
            'passport_series': forms.TextInput(attrs={'class': 'form-control'}),
            'birth_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'hemis_id': forms.TextInput(attrs={'class': 'form-control'}),
        }

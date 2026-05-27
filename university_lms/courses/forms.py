from django import forms
from django.utils.translation import gettext_lazy as _
from .models import Subject, Course, CourseMaterial


class SubjectForm(forms.ModelForm):
    class Meta:
        model = Subject
        fields = ['name_uz', 'name_ru', 'name_en', 'code', 'credit_hours', 'faculty']
        widgets = {f: forms.TextInput(attrs={'class': 'form-control'}) for f in ['name_uz', 'name_ru', 'name_en', 'code']}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['credit_hours'].widget.attrs['class'] = 'form-control'
        self.fields['faculty'].widget.attrs['class'] = 'form-select'


class CourseForm(forms.ModelForm):
    class Meta:
        model = Course
        fields = ['subject', 'teacher', 'group', 'semester', 'academic_year']
        widgets = {
            'subject': forms.Select(attrs={'class': 'form-select'}),
            'teacher': forms.Select(attrs={'class': 'form-select'}),
            'group': forms.Select(attrs={'class': 'form-select'}),
            'semester': forms.NumberInput(attrs={'class': 'form-control'}),
            'academic_year': forms.TextInput(attrs={'class': 'form-control'}),
        }


class MaterialForm(forms.ModelForm):
    class Meta:
        model = CourseMaterial
        fields = ['title', 'description', 'material_type', 'file', 'url', 'content', 'order', 'is_published']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'material_type': forms.Select(attrs={'class': 'form-select'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
            'url': forms.URLInput(attrs={'class': 'form-control'}),
            'content': forms.Textarea(attrs={'class': 'form-control', 'rows': 10}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }

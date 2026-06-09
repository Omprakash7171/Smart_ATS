from django import forms
from .models import Job, Interview

class JobForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['company', 'title', 'location', 'salary', 'description', 'required_skills']
        widgets = {
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Acme Corp'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Senior Python Developer'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Remote, New York, NY'}),
            'salary': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. $80k-$120k'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 8, 'placeholder': 'Describe the job role, responsibilities, and requirements...'}),
            'required_skills': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Python, Django, PostgreSQL, REST APIs, AWS'}),
        }

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)


class InterviewForm(forms.ModelForm):
    class Meta:
        model = Interview
        fields = ['date', 'notes']
        widgets = {
            'date': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }

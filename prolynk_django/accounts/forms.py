from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import User

class CustomUserCreationForm(UserCreationForm):
    SKILL_CHOICES = [
        ('', 'Select a skill'),
        ('plumbing', 'Plumbing'),
        ('electrical', 'Electrical'),
        ('carpentry', 'Carpentry'),
        ('painting', 'Painting'),
        ('masonry', 'Masonry'),
        ('it', 'IT Support'),
        ('cleaning', 'Cleaning'),
    ]

    role = forms.ChoiceField(choices=User.ROLE_CHOICES)
    skills = forms.MultipleChoiceField(
        choices=SKILL_CHOICES,
        required=False,
        widget=forms.SelectMultiple(attrs={'size': '6'}),
        help_text='Select one or more skills if you are a skilled worker',
    )
    location = forms.CharField()

    class Meta:
        model = User
        fields = ('username', 'email', 'role', 'skills', 'location', 'password1', 'password2')

    def clean(self):
        cleaned_data = super().clean()
        role = cleaned_data.get('role')
        skills = cleaned_data.get('skills')

        if role == 'worker':
            if not skills:
                self.add_error('skills', 'Please select at least one skill for a skilled worker.')
            else:
                cleaned_data['skills'] = ', '.join(skills)
        else:
            cleaned_data['skills'] = ''

        return cleaned_data
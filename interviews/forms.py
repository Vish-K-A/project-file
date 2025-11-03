from django import forms
from .models import InterviewOutline, Skill

class InterviewOutlineForm(forms.ModelForm):
    """
    A form for creating and updating InterviewOutline objects.
    """
    class Meta:
        model = InterviewOutline
        
        fields = [
            'title', 
            'description', 
            'evaluation_criteria', 
            'skills', 
            'roles_responsibilities'
        ]

        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Senior Python Developer'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'evaluation_criteria': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'roles_responsibilities': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            
            'skills': forms.CheckboxSelectMultiple,
        }

        # Optional: Customize the labels shown to the user
        labels = {
            'title': 'Interview Title',
            'evaluation_criteria': 'Evaluation Criteria',
            'skills': 'Required Skills',
            'roles_responsibilities': 'Roles and Responsibilities',
        }

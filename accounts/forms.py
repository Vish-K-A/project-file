from django import forms
from django.contrib.auth.models import User
from django.contrib.auth import authenticate



# Choices for the user role
ROLE_CHOICES = (
    ("candidate", "I am a Candidate"),
    ("hr", "I am an HR Professional"),
)

class UserRegisterForm(forms.Form):
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    email = forms.EmailField(required=True)
    password = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirm password', widget=forms.PasswordInput)
    role = forms.ChoiceField(choices=ROLE_CHOICES, widget=forms.RadioSelect)

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return email

    def clean_password2(self):
        # Check that the two password entries match
        password = self.cleaned_data.get("password")
        password2 = self.cleaned_data.get("password2")
        if password and password2 and password != password2:
            raise forms.ValidationError("Passwords don't match")
        return password2
    

#login form
class LoginForm(forms.Form):
    """
    Form for user login. Includes role checking to ensure HR professionals
    and candidates use the correct login page.
    """
    email = forms.EmailField(
        label="Email Address",
        widget=forms.EmailInput(attrs={'placeholder': 'e.g., name@company.com'})
    )
    password = forms.CharField(
        label="Password",
        widget=forms.PasswordInput(attrs={'placeholder': 'Enter your password'})
    )
    # The role will be passed from the URL and stored in this hidden field.
    role = forms.CharField(widget=forms.HiddenInput())

    def clean(self):
        cleaned_data = super().clean()
        email = cleaned_data.get('email')
        password = cleaned_data.get('password')
        role = cleaned_data.get('role')

        if email and password and role:
            try:
                # Find the user by their email address
                user_obj = User.objects.get(email=email)
            except User.DoesNotExist:
                # Raise an error if no user with that email exists
                raise forms.ValidationError("Invalid email or password. Please try again.")

            # Check if the user's role matches the login page they are on
            is_hr = hasattr(user_obj, 'profile') and user_obj.profile.is_hr_professional
            
            if role == 'hr' and not is_hr:
                raise forms.ValidationError("This email is not registered as an HR Professional.")
            elif role == 'candidate' and is_hr:
                raise forms.ValidationError("This email is not registered as a Candidate.")

            # Authenticate the user. We use user_obj.username because Django's
            # authenticate function requires the username.
            self.user_cache = authenticate(username=user_obj.username, password=password)

            if self.user_cache is None:
                # This means the password was incorrect
                raise forms.ValidationError("Invalid email or password. Please try again.")
        
        return cleaned_data
    

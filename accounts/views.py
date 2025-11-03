from django.shortcuts import render, redirect
from django.contrib.auth.models import User
from .forms import UserRegisterForm, LoginForm # Make sure LoginForm is imported
from .models import Profile
from django.contrib.auth import login # Make sure login is imported
from django.contrib import messages

def register(request, role):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = User.objects.create_user(
                username=form.cleaned_data['email'],
                email=form.cleaned_data['email'],
                password=form.cleaned_data['password'],
                first_name=form.cleaned_data['first_name'],
                last_name=form.cleaned_data['last_name']
            )
            profile = Profile.objects.create(user=user)
            
            # Get the role from the submitted form
            user_role = form.cleaned_data['role']
            if form.cleaned_data['role'] == 'hr':
                profile.is_hr_professional = True
                profile.save()
            
            # Redirect to the login page for the specific role
            messages.success(request,f'Your account has been created! You are now able to log in')
            return redirect('login', role=user_role)
    else:
        form = UserRegisterForm(initial={'role': role})
    
    # Add 'role' to the context dictionary here
    return render(request, 'accounts/register.html', {'form': form, 'role': role})

def login_view(request, role):
    """
    Handles user login. The 'role' parameter from the URL determines
    whether an HR professional or a candidate is logging in.
    """
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = form.user_cache
            if user is not None:
                login(request, user)
                
                messages.success(request,f'You have been successfully logged in!')
                return redirect('pages-home') 
    else:
        form = LoginForm(initial={'role': role})

    return render(request, 'accounts/login.html', {'form': form, 'role': role})


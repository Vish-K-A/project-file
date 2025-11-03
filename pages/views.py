# In pages/views.py
from django.shortcuts import render
from django.contrib import messages

def home(request):
    if 'next' in request.GET:
        messages.error(request, "You must be logged in to view that page.")


    context = {
        'title': 'Home'
    }
    return render(request, 'pages/home.html', context)

def features(request):
    context = {
        'title': 'Features'
    }
    return render(request, 'pages/features.html', context)

# Add this function for your new URL path
def how_it_works(request):
    context = {
        'title': 'How It Works'
    }
    return render(request, 'pages/how_it_works.html', context)
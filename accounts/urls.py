# In accounts/urls.py
from django.urls import path
from . import views
from django.contrib.auth import views as auth_views

urlpatterns = [
    # The <str:role> part captures "hr" or "candidate" from the URL
    # and passes it as an argument to the view.
    path('register/<str:role>/', views.register, name='register'),
    # Add the new Login URLs
    path('login/<str:role>/', views.login_view, name='login'),
    path('logout/', auth_views.LogoutView.as_view(template_name='accounts/logout.html'), name='logout'),
]
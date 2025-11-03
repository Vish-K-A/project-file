from django.urls import path
from . import views


urlpatterns = [
    # The new dashboard page
    path("", views.hr_dashboard, name='hr-dashboard'),
    
    # Your existing create page
    path("create/", views.create_interview, name='create-interview'),
    
    
    path("edit/<int:pk>/", views.edit_interview_outline, name='edit-interview'),


    path("delete/<int:pk>/", views.delete_interview, name='delete-interview'),

    path("my-interviews/", views.candidate_dashboard, name='candidate-dashboard'),

    path("<int:pk>/start/", views.interview_start_page, name='interview-start'),
    
    
    path("session/<int:pk>/start/", views.start_interview_session, name='start-interview-session'),
    
    # This is the main interview page
    path("session/<int:session_pk>/room/", views.interview_room, name='interview-room'),




    # A new page on the HR dashboard to see all completed sessions
    path("hr-results/", views.hr_results_list, name='hr-results-list'),
    
    #The detail page for a single candidate's results
    path("hr-results/<int:session_pk>/", views.hr_result_detail, name='hr-result-detail'),
]
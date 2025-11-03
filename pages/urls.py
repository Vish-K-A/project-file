from django.urls import path
from . import views


urlpatterns = [
    path("features/", views.features,name ='pages-features'),
    path("", views.home,name ='pages-home'),
    path("works/", views.how_it_works,name ='pages-how-it-works'),

]

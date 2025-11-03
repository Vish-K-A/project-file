from django.contrib import admin
from .models import InterviewOutline, Skill, InterviewSession

# Register your models here.
admin.site.register(InterviewOutline)
admin.site.register(Skill)
admin.site.register(InterviewSession)
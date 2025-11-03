from django.db import models
from django.contrib.auth.models import User

# This model extends Django's built-in User model
class Profile(models.Model):
    
    user = models.OneToOneField(User, on_delete=models.CASCADE)

   
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)

    
    is_hr_professional = models.BooleanField(default=False)

    def __str__(self):
        return f'{self.user.username} Profile'
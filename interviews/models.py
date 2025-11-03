from django.db import models
# Make sure to import the User model from django's auth system
from django.contrib.auth.models import User

class Skill(models.Model):
    """Represents a single, reusable skill."""
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name

class InterviewOutline(models.Model):
    """
    This model stores the structure and criteria for an interview
    that an HR user creates.
    """

    title = models.CharField(max_length=255, help_text="e.g., Senior Python Developer")

    creator = models.ForeignKey(User, on_delete=models.CASCADE)


    description = models.TextField(help_text="A general overview of the interview's purpose.")
    evaluation_criteria = models.TextField(help_text="List the criteria for assessing the candidate.")

    skills = models.ManyToManyField(Skill, help_text="Select the skills required for this role.")
    roles_responsibilities = models.TextField(help_text="Outline the key responsibilities of the job.")

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True) # Good practice to keep this

    def __str__(self):
        # The title is a more reliable and readable name
        return self.title


class InterviewSession(models.Model):
    """
    Represents a single attempt by a candidate for a
    specific interview outline.
    """
    STATUS_CHOICES = [
        ('not_started', 'Not Started'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
    ]

    # Links to the candidate taking the interview
    candidate = models.ForeignKey(User, on_delete=models.CASCADE)
    
    # Links to the interview structure they are following
    interview_outline = models.ForeignKey(InterviewOutline, on_delete=models.CASCADE)
    
    # Tracks the state of this specific session
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='not_started')
    
    started_at = models.DateTimeField(auto_now_add=True)
    completed_at = models.DateTimeField(null=True, blank=True)


    overall_rating = models.FloatField(null=True, blank=True, help_text="AI-generated overall score (e.g., 8.5)")
    overall_summary_text = models.TextField(null=True, blank=True, help_text="AI-generated text summary")
    skills_summary_json = models.JSONField(null=True, blank=True, help_text="AI-generated skill match analysis")

    def __str__(self):
        return f"{self.candidate.username}'s session for {self.interview_outline.title}"
    


class GeneratedQuestion(models.Model):
    """
    Stores a single question generated for a specific session.
    """
    # Link to the specific interview session
    session = models.ForeignKey(InterviewSession, on_delete=models.CASCADE, related_name="questions")
    
    # Link to the skill this question is testing (can be null for general questions)
    skill = models.ForeignKey(Skill, on_delete=models.SET_NULL, null=True, blank=True)
    
    question_text = models.TextField()
    order = models.PositiveIntegerField(help_text="The order in which to ask the question")

    # We will store the candidate's answer and AI feedback here later
    answer = models.TextField(null=True, blank=True)
    feedback = models.TextField(null=True, blank=True)

    class Meta:
        # Ensures questions are ordered correctly by session
        ordering = ['session', 'order']

    def __str__(self):
        return f"Q{self.order}: {self.question_text[:50]}..."
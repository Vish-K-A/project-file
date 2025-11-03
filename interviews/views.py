from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .forms import InterviewOutlineForm
from .models import InterviewOutline, Skill, InterviewSession, GeneratedQuestion
from accounts.models import Profile
from . import ai_utils # For AI functions
from django.utils import timezone
from django.contrib import messages


# Create your views here.
@login_required
def hr_dashboard(request):
    """
    Displays a dashboard for the HR user, listing all interviews
    they have created. (Now viewable by candidates).
    """
    if not hasattr(request.user, 'profile') or not request.user.profile.is_hr_professional:
        messages.error(request, "You must be an HR professional to access that page.")
        return redirect('pages-home')
    
    my_interviews = InterviewOutline.objects.filter(creator=request.user).order_by('-created_at')
    
    return render(request, 'interviews/hr_dashboard.html', {'interviews': my_interviews})


@login_required
def create_interview(request):
    """
    View for HR professionals to create a new interview outline.
    """
    if not hasattr(request.user, 'profile') or not request.user.profile.is_hr_professional:
        return redirect('home')

    if request.method == 'POST':
        form = InterviewOutlineForm(request.POST)
        if form.is_valid():
            interview = form.save(commit=False) 
            interview.creator = request.user 
            interview.save()
            form.save_m2m() 
            return redirect('hr-dashboard') 
    else:
        form = InterviewOutlineForm()

    return render(request, 'interviews/create_interview.html', {'form': form})


@login_required
def edit_interview_outline(request, pk):
    """
    View for an HR professional to edit one of their own
    interview outlines.
    """
    interview = get_object_or_404(InterviewOutline, pk=pk, creator=request.user)

    if request.method == 'POST':
        form = InterviewOutlineForm(request.POST, instance=interview)
        if form.is_valid():
            form.save() 
            return redirect('hr-dashboard')
    else:
        form = InterviewOutlineForm(instance=interview)

    return render(request, 'interviews/create_interview.html', {
        'form': form,
        'interview': interview 
    })


@login_required
def delete_interview(request, pk):
    """
    View for an HR professional to delete one of their own
    interview outlines after confirming.
    """
    interview = get_object_or_404(InterviewOutline, pk=pk, creator=request.user)

    if request.method == 'POST':
        interview.delete()
        return redirect('hr-dashboard')
    
    return render(request, 'interviews/delete_interview_confirm.html', {
        'interview': interview
    })


@login_required 
def interview_start_page(request, pk):
    """
    Page for a logged-in candidate to see interview details
    before starting. (Now viewable by HR).
    """
 

    interview = get_object_or_404(InterviewOutline, pk=pk)
    
    return render(request, 'interviews/interview_start_page.html', {
        'interview': interview
    })


@login_required
def start_interview_session(request, pk):
    """
    Creates a new InterviewSession and generates AI questions.
    (This is the correct, AI-powered version)
    """
    interview_outline = get_object_or_404(InterviewOutline, pk=pk)
    


    session, created = InterviewSession.objects.get_or_create(
        candidate=request.user,
        interview_outline=interview_outline,
    )


    if created:
        session.status = 'in_progress'
        session.save()
        
        
        question_list = ai_utils.generate_ai_questions(interview_outline)
        
        # 2. Loop through the AI-generated questions and create them
        for i, question_text in enumerate(question_list):
            GeneratedQuestion.objects.create(
                session=session,
                question_text=question_text,
                order=i + 1  # Use the loop index for order
            )

    # If session already existed, just set status
    elif session.status != 'completed':
        session.status = 'in_progress'
        session.save()

    # Redirect to the interview room
    return redirect('interview-room', session_pk=session.pk)

# In views.py
@login_required
def interview_room(request, session_pk):
    """
    The main page where the candidate answers questions.
    (This is the final, correct version)
    """
    session = get_object_or_404(InterviewSession, pk=session_pk, candidate=request.user)
    interview_outline = session.interview_outline # We need this for context

    last_question = GeneratedQuestion.objects.filter(
        session=session, 
        answer__isnull=False
    ).order_by('-order').first()

    current_question = GeneratedQuestion.objects.filter(
        session=session, 
        answer__isnull=True
    ).order_by('order').first()

    if not current_question:
        # --- THIS IS THE FINAL "COMPLETED" BLOCK ---
        
        # 1. Check if summary was already generated to avoid re-running
        if session.status != 'completed':
            session.status = 'completed'
            session.completed_at = timezone.now()
            
            # 2. Call the new AI function to get the overall summary
            summary_data = ai_utils.generate_ai_summary(session)
            
            # 3. Save the summary data to the model
            session.overall_rating = summary_data.get('overall_rating')
            session.overall_summary_text = summary_data.get('ai_summary_text')
            session.skills_summary_json = summary_data.get('skills_summary')
            
            session.save()
        
        #
        return render(request, 'interviews/interview_completed.html', {
            'session': session
        })
        

    if request.method == 'POST':
        answer_text = request.POST.get('answer', '')
        current_question.answer = answer_text
        
        # This is the "genuine" feedback call, which is correct
        feedback_text = ai_utils.get_ai_feedback(
            interview_outline,  
            current_question.question_text, 
            answer_text
        )
        current_question.feedback = feedback_text
        
        current_question.save()

        return redirect('interview-room', session_pk=session.pk)

    
    return render(request, 'interviews/interview_room.html', {
        'session': session,
        'outline': interview_outline,
        'question': current_question,
        'last_question': last_question
    })

@login_required
def candidate_dashboard(request):
    """
    Displays a dashboard for the logged-in candidate, listing all
    interviews they can take.
    """
   
    all_interviews = InterviewOutline.objects.all().order_by('-created_at')
    
   
    my_sessions = InterviewSession.objects.filter(
        candidate=request.user
    )
    
    
    session_map = {session.interview_outline_id: session for session in my_sessions}

    
    interviews_with_status = []
    for interview in all_interviews:
        session = session_map.get(interview.pk)
        interviews_with_status.append({
            'interview': interview,
            'session': session  
        })

    
    return render(request, 'interviews/candidate_dashboard.html', {
        'interviews_with_status': interviews_with_status,
    })





# hr results page
@login_required
def hr_results_list(request):
    """
    Shows the HR user a list of all candidates who have
    completed their interviews.
    """
    # Ensure user is HR
    if not hasattr(request.user, 'profile') or not request.user.profile.is_hr_professional:
        return redirect('home') 

    
    my_outlines = InterviewOutline.objects.filter(creator=request.user)
    
    
    completed_sessions = InterviewSession.objects.filter(
        interview_outline__in=my_outlines,
        status='completed'
    ).order_by('-completed_at')

    return render(request, 'interviews/hr_results_list.html', {
        'sessions': completed_sessions
    })


@login_required
def hr_result_detail(request, session_pk):
    """
    Shows the HR user the detailed Q&A for a single
    candidate's completed session.
    """
    
    session = get_object_or_404(InterviewSession, pk=session_pk)
    

    if session.interview_outline.creator != request.user:
        return redirect('hr-dashboard')

    all_questions = GeneratedQuestion.objects.filter(
        session=session
    ).order_by('order')

  
    return render(request, 'interviews/hr_result_detail.html', {
        'session': session,
        'all_questions': all_questions
    })
import google.generativeai as genai
from django.conf import settings
import json

# Configure the Gemini API
genai.configure(api_key=settings.GOOGLE_API_KEY)

# Setting up the model
generation_config = {
  "temperature": 0.7,
  "top_p": 1,
  "top_k": 1,
  "max_output_tokens": 2048,
}
model = genai.GenerativeModel(model_name="gemini-2.5-pro",
                              generation_config=generation_config)



def get_ai_feedback(interview_outline, question_text, answer_text):
    """
    Calls the Gemini API to get HR-FOCUSED feedback on a candidate's answer.
    """
    if not answer_text or answer_text.strip() == "":
        return "The candidate did not provide an answer."


    skills_list = [skill.name for skill in interview_outline.skills.all()]
    skills_str = ", ".join(skills_list) if skills_list else "Not specified"

    # This is the HR evaluation.
    prompt_parts = [
        "You are an expert HR analyst and tech recruiter.",
        "Your task is to write an evaluation of a candidate's answer. This evaluation is **for the HR Manager**, not for the candidate.",
        "Base your evaluation strictly on the provided job context and evaluation criteria.",
        "Be objective. Does the answer demonstrate the required skills? Is it a strong or weak answer?",
        "Format your feedback as a concise, 2-3 item bulleted list.",
        "\n--- JOB CONTEXT ---",
        f"JOB TITLE: {interview_outline.title}",
        f"JOB DESCRIPTION: {interview_outline.description}",
        f"REQUIRED SKILLS: {skills_str}",
        f"EVALUATION CRITERIA: {interview_outline.evaluation_criteria}",
        "\n--- INTERVIEW IN PROGRESS ---",
        f"QUESTION ASKED:",
        question_text,
        "\nCANDIDATE'S ANSWER:",
        answer_text,
        "\n---",
        "YOUR EVALUATION (for HR Manager):",
    ]

    try:
        response = model.generate_content(prompt_parts)
        return response.text
    except Exception as e:
        print(f"Error calling Google AI: {e}")
        return "An error occurred while generating feedback."


def generate_ai_questions(interview_outline):
    
   
    skills_list = [skill.name for skill in interview_outline.skills.all()]
    skills_str = ", ".join(skills_list) if skills_list else "the required skills"

    # --- This is the Prompt ---
    prompt_parts = [
        "You are an expert AI interviewer.",
        "Your task is to generate a list of 5-7 interview questions for a candidate.",
        "The questions should be based on the following job details.",
        f"\nJOB TITLE: {interview_outline.title}",
        f"JOB DESCRIPTION: {interview_outline.description}",
        f"REQUIRED SKILLS: {skills_str}",
        "\nINSTRUCTIONS:",
        "1. Include a brief, friendly opener (e.g., 'Welcome! Please tell me about yourself.')",
        
        # --- FIX 2: This instruction is new and more specific ---
        "2. Generate 3-5 technical or behavioral questions. **These questions must be creative and varied.** Do not just ask 'Tell me about [Skill]'. Ask about specific scenarios, challenges, or best practices related to the skills and job description.",
        
        "3. Include a brief, friendly closer (e.g., 'That's all my questions. Do you have any for me?')",
        "4. Return *only* the list of questions.",
        "5. Separate each question with a newline, and start each question with 'Q: '",
        "\n---",
        "GENERATED QUESTIONS:",
    ]

    try:
        
        response = model.generate_content(prompt_parts)
        questions_list = []
        
        for line in response.text.split('\n'):
            if line.strip().startswith("Q:"):
                # Remove the "Q: " prefix and add the clean question
                questions_list.append(line.strip()[3:])
        
        # If parsing failed or returned nothing, use a fallback
        if not questions_list:
            raise Exception("AI returned no parsable questions.")
            
        return questions_list
        
    except Exception as e:
        print(f"Error calling Google AI for questions: {e}")
    
        return [
            "Welcome! To start, please tell me a little bit about yourself and why you're interested in this role.",
            f"Tell me about a project where you used {skills_str}.",
            "That's all the questions I have. Do you have any questions for me about the role or the team?"
        ]
    



    """
    Calls Gemini to generate a final, overall summary of the
    entire interview session.
    """
def generate_ai_summary(session):

    # 1. Get the context
    outline = session.interview_outline
    all_qas = session.questions.all() # Use related_name 'questions'
    
    transcript = ""
    for qa in all_qas:
        transcript += f"Question: {qa.question_text}\n"
        transcript += f"Answer: {qa.answer}\n"
        transcript += f"Evaluation: {qa.feedback}\n---\n"
        
    if not transcript:
        return {"error": "No questions were answered."}

    # 3. Get the list of required skills
    skills_list = [skill.name for skill in outline.skills.all()]
    skills_str = ", ".join(skills_list) if skills_list else "Not specified"

    # 4. Create the prompt for the AI
    prompt_parts = [
        "You are an expert HR Director. Your task is to write a final, overall summary of a candidate's interview based on the provided transcript and job requirements.",
        "You must respond **only** with a valid JSON object.",
        "The JSON object must have three keys: 'overall_rating', 'skills_summary', and 'ai_summary_text'.",
        
        "1. 'overall_rating': A single float (e.g., 8.5) from 1-10, representing the candidate's overall fit.",
        "2. 'skills_summary': An array of objects. For each required skill, create an object {'skill': 'Skill Name', 'matched': true/false}.",
        "3. 'ai_summary_text': A 2-3 sentence text summary for the HR manager, including strengths and a key 'Area for follow-up'.",
        
        "\n--- JOB CONTEXT ---",
        f"JOB TITLE: {outline.title}",
        f"REQUIRED SKILLS: {skills_str}",
        f"EVALUATION CRITERIA: {outline.evaluation_criteria}",
        
        "\n--- FULL INTERVIEW TRANSCRIPT ---",
        transcript,
        
        "\n---",
        "YOUR JSON RESPONSE:",
    ]

    try:
        response = model.generate_content(prompt_parts)
        
        json_text = response.text.strip().replace("```json", "").replace("```", "").strip()
        
        #
        summary_data = json.loads(json_text)
        return summary_data
        
    except Exception as e:
        print(f"Error generating or parsing AI summary: {e}")
        return {
            "overall_rating": 0.0,
            "skills_summary": [],
            "ai_summary_text": f"An error occurred while generating the final summary. {e}",
        }

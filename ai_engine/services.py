import os
import re
import logging
from datetime import datetime
from django.conf import settings
from django.utils import timezone

logger = logging.getLogger(__name__)

try:
    import openai
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    logger.warning("OpenAI package not installed. AI analysis will use mock mode.")

try:
    import PyPDF2
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

try:
    import docx
    DOCX_AVAILABLE = True
except ImportError:
    DOCX_AVAILABLE = False


def extract_text_from_pdf(file_path):
    if not PDF_AVAILABLE:
        return "[PDF parser not available]"
    try:
        text = []
        with open(file_path, 'rb') as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text.append(page_text)
        return '\n'.join(text)
    except Exception as e:
        logger.error(f"PDF extraction error: {e}")
        return ""


def extract_text_from_docx(file_path):
    if not DOCX_AVAILABLE:
        return "[DOCX parser not available]"
    try:
        doc = docx.Document(file_path)
        return '\n'.join([p.text for p in doc.paragraphs if p.text])
    except Exception as e:
        logger.error(f"DOCX extraction error: {e}")
        return ""


def extract_resume_text(file_path):
    if not os.path.exists(file_path):
        logger.error(f"File not found: {file_path}")
        return ""
    ext = os.path.splitext(file_path)[1].lower()
    if ext == '.pdf':
        return extract_text_from_pdf(file_path)
    elif ext in ('.docx', '.doc'):
        return extract_text_from_docx(file_path)
    return ""


def analyze_with_openai(resume_text, job):
    if not OPENAI_AVAILABLE or not settings.OPENAI_API_KEY:
        return None

    try:
        client = openai.OpenAI(api_key=settings.OPENAI_API_KEY)

        prompt = f"""You are an expert HR AI assistant. Analyze this resume against the job description.

Job Title: {job.title}
Job Description: {job.description}
Required Skills: {job.required_skills}

Resume Content:
{resume_text[:8000]}

Provide a JSON analysis with exactly these fields:
- match_score (0-100 integer)
- matching_skills (comma-separated)
- missing_skills (comma-separated)
- strengths (comma-separated)
- weaknesses (comma-separated)
- recommendation (one of: Strong Hire, Hire, Consider, Not Recommended)
- feedback (2-3 sentence summary)

Return ONLY valid JSON, no markdown formatting."""

        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an AI resume analyzer. Return only valid JSON."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,
            max_tokens=1000,
        )

        content = response.choices[0].message.content.strip()
        content = re.sub(r'^```(?:json)?\s*', '', content)
        content = re.sub(r'\s*```$', '', content)

        import json
        result = json.loads(content)
        return result

    except Exception as e:
        logger.error(f"OpenAI API error: {e}")
        return None


def mock_analyze(resume_text, job):
    resume_lower = resume_text.lower()
    job_skills_text = (job.required_skills or '') + ' ' + (job.description or '')
    job_skills_lower = job_skills_text.lower()
    common_techs = [
        'python', 'django', 'javascript', 'react', 'angular', 'vue', 'node',
        'java', 'spring', 'c++', 'c#', 'dotnet', 'ruby', 'rails', 'php',
        'laravel', 'go', 'rust', 'swift', 'kotlin', 'typescript', 'html',
        'css', 'sql', 'postgresql', 'mysql', 'mongodb', 'redis', 'aws',
        'azure', 'gcp', 'docker', 'kubernetes', 'terraform', 'git', 'linux',
        'rest', 'graphql', 'api', 'agile', 'scrum', 'machine learning',
        'data science', 'ai', 'deep learning', 'nlp', 'computer vision',
        'flask', 'fastapi', 'bootstrap', 'tailwind', 'jquery', 'sass',
        'redux', 'webpack', 'babel', 'nginx', 'apache', 'celery',
        'rabbitmq', 'kafka', 'pandas', 'numpy', 'tensorflow', 'pytorch',
        'scikit-learn', 'tableau', 'power bi', 'excel', 'jira', 'confluence',
    ]

    matching = []
    missing = []
    for tech in common_techs:
        in_resume = tech in resume_lower
        in_job = tech in job_skills_lower
        if in_resume and in_job:
            matching.append(tech.title())
        elif in_job and not in_resume:
            missing.append(tech.title())

    score = min(100, max(0, len(matching) * 10 + 30 - len(missing) * 5))
    if matching:
        score = min(100, 40 + len(matching) * 8 - len(missing) * 4)
    score = max(5, min(95, score))

    strengths = matching[:4] if matching else ['Good overall profile']
    weaknesses = missing[:4] if missing else ['Limited work experience details']

    if score >= 80:
        recommendation = 'Strong Hire'
    elif score >= 65:
        recommendation = 'Hire'
    elif score >= 45:
        recommendation = 'Consider'
    else:
        recommendation = 'Not Recommended'

    feedback = (
        f"The candidate has {len(matching)} matching skills including {', '.join(matching[:4])}. "
        f"They are missing {len(missing)} key skills such as {', '.join(missing[:3])}. "
        f"Overall match score is {score}/100. Recommendation: {recommendation}."
    )

    return {
        'match_score': score,
        'matching_skills': ', '.join(matching),
        'missing_skills': ', '.join(missing),
        'strengths': ', '.join(strengths),
        'weaknesses': ', '.join(weaknesses),
        'recommendation': recommendation,
        'feedback': feedback,
    }


def analyze_resume(application_id):
    from applications.models import Application

    try:
        application = Application.objects.select_related('job', 'candidate__candidate_profile').get(id=application_id)
    except Application.DoesNotExist:
        logger.error(f"Application {application_id} not found")
        return

    if not application.resume:
        logger.warning(f"Application {application_id} has no resume")
        return

    try:
        resume_text = extract_resume_text(application.resume.path)
    except Exception as e:
        logger.error(f"Failed to extract resume text for app {application_id}: {e}")
        resume_text = ""

    if not resume_text.strip():
        profile = getattr(application.candidate, 'candidate_profile', None)
        if profile and profile.skills:
            resume_text = f"Skills: {profile.skills}\nEducation: {profile.education or ''}"
        else:
            resume_text = "No resume content could be extracted."

    job = application.job

    if OPENAI_AVAILABLE and settings.OPENAI_API_KEY:
        result = analyze_with_openai(resume_text, job)
        if result is None:
            logger.warning(
                f"OpenAI analysis failed for application {application_id}, "
                "falling back to mock analyzer"
            )
            result = mock_analyze(resume_text, job)
    else:
        result = mock_analyze(resume_text, job)

    if result:
        application.ai_score = result.get('match_score', 0)
        application.ai_matching_skills = result.get('matching_skills', '')
        application.ai_missing_skills = result.get('missing_skills', '')
        application.ai_strengths = result.get('strengths', '')
        application.ai_weaknesses = result.get('weaknesses', '')
        application.ai_recommendation = result.get('recommendation', '')
        application.ai_feedback = result.get('feedback', '')
        application.ai_analyzed_at = timezone.now()
        application.save()
        logger.info(f"AI analysis completed for application {application_id}")

    # Auto-rank: update applications order
    rank_applications(job)


def rank_applications(job):
    from applications.models import Application
    applications = Application.objects.filter(job=job).exclude(ai_score__isnull=True).order_by('-ai_score')
    for idx, app in enumerate(applications, 1):
        if idx <= 3 and app.ai_score and app.ai_score >= 60:
            if app.status == Application.Status.PENDING:
                app.status = Application.Status.SHORTLISTED
                app.save()

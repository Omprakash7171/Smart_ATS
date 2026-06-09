from django.conf import settings

def site_context(request):
    return {
        'SITE_NAME': 'Smart ATS',
        'SITE_TAGLINE': 'AI-Powered Applicant Tracking System',
    }

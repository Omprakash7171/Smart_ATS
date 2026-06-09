from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db.models import Count, Avg, Q
from django.http import JsonResponse

from jobs.models import Job, Interview
from applications.models import Application
from accounts.models import User


@login_required
def home(request):
    if request.user.is_recruiter():
        return recruiter_dashboard(request)
    return candidate_dashboard(request)


def recruiter_dashboard(request):
    jobs = Job.objects.filter(recruiter=request.user)
    total_jobs = jobs.count()
    total_applicants = Application.objects.filter(job__in=jobs).count()
    shortlisted = Application.objects.filter(job__in=jobs, status='SHORTLISTED').count()
    interviews = Interview.objects.filter(recruiter=request.user).count()

    avg_score = Application.objects.filter(job__in=jobs).exclude(ai_score__isnull=True).aggregate(Avg('ai_score'))
    avg_score = round(avg_score['ai_score__avg'] or 0, 1)

    recent_applications = Application.objects.filter(job__in=jobs).select_related(
        'candidate', 'job'
    ).order_by('-applied_at')[:10]

    status_counts = Application.objects.filter(job__in=jobs).values('status').annotate(count=Count('id'))
    status_labels = [item['status'] for item in status_counts]
    status_data = [item['count'] for item in status_counts]

    top_jobs = jobs.annotate(app_count=Count('applications')).order_by('-app_count')[:5]
    job_labels = [j.title[:20] for j in top_jobs]
    job_data = [j.app_count for j in top_jobs]

    score_ranges = {
        '90-100': Application.objects.filter(job__in=jobs, ai_score__gte=90).count(),
        '70-89': Application.objects.filter(job__in=jobs, ai_score__gte=70, ai_score__lt=90).count(),
        '50-69': Application.objects.filter(job__in=jobs, ai_score__gte=50, ai_score__lt=70).count(),
        '0-49': Application.objects.filter(job__in=jobs, ai_score__lt=50).count(),
    }

    job_scores = []
    for job in jobs:
        app_scores = job.applications.exclude(ai_score__isnull=True).values_list('ai_score', flat=True)
        if app_scores:
            job_avg = round(sum(app_scores) / len(app_scores), 1)
        else:
            job_avg = None
        job_scores.append({'job': job, 'avg_score': job_avg, 'count': len(app_scores)})

    context = {
        'total_jobs': total_jobs,
        'total_applicants': total_applicants,
        'shortlisted': shortlisted,
        'avg_score': avg_score,
        'interviews': interviews,
        'recent_applications': recent_applications,
        'status_labels': status_labels,
        'status_data': status_data,
        'job_labels': job_labels,
        'job_data': job_data,
        'score_90_100': score_ranges.get('90-100', 0),
        'score_70_89': score_ranges.get('70-89', 0),
        'score_50_69': score_ranges.get('50-69', 0),
        'score_0_49': score_ranges.get('0-49', 0),
        'job_scores': job_scores,
        'is_recruiter': True,
    }
    return render(request, 'dashboard/recruiter_dashboard.html', context)


def candidate_dashboard(request):
    applications = Application.objects.filter(candidate=request.user).select_related('job')
    total_applications = applications.count()
    interviews = Interview.objects.filter(candidate=request.user).select_related('job')

    status_counts = applications.values('status').annotate(count=Count('id'))
    status_labels = [item['status'] for item in status_counts]
    status_data = [item['count'] for item in status_counts]

    recommended_jobs = Job.objects.filter(is_active=True).exclude(
        applications__candidate=request.user
    )[:5]

    application_scores = applications.exclude(ai_score__isnull=True).values_list('ai_score', flat=True)
    avg_score = round(sum(application_scores) / len(application_scores), 1) if application_scores else 0

    context = {
        'total_applications': total_applications,
        'applications': applications,
        'interviews': interviews,
        'status_labels': status_labels,
        'status_data': status_data,
        'recommended_jobs': recommended_jobs,
        'avg_score': avg_score,
        'is_recruiter': False,
    }
    return render(request, 'dashboard/candidate_dashboard.html', context)


@login_required
def analytics_data(request):
    if not request.user.is_recruiter():
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    jobs = Job.objects.filter(recruiter=request.user)
    applications = Application.objects.filter(job__in=jobs)

    total_apps = applications.count()
    avg_score = applications.exclude(ai_score__isnull=True).aggregate(Avg('ai_score'))['ai_score__avg'] or 0

    status_dist = list(applications.values('status').annotate(count=Count('id')))
    monthly_apps = list(applications.extra(
        select={'month': "to_char(applied_at, 'YYYY-MM')"}
    ).values('month').annotate(count=Count('id')).order_by('month'))

    return JsonResponse({
        'total_applications': total_apps,
        'average_score': round(avg_score, 1),
        'status_distribution': status_dist,
        'monthly_applications': monthly_apps,
    })

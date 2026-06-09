import os
import logging
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.conf import settings
from django.http import JsonResponse
from .models import Application
from jobs.models import Job

logger = logging.getLogger(__name__)

@login_required
def apply_job(request, job_id):
    job = get_object_or_404(Job, pk=job_id, is_active=True)
    if not request.user.is_candidate():
        messages.error(request, 'Only candidates can apply for jobs.')
        return redirect('jobs:detail', pk=job_id)

    existing = Application.objects.filter(candidate=request.user, job=job).first()
    if existing:
        messages.warning(request, 'You have already applied for this job.')
        return redirect('jobs:detail', pk=job_id)

    if request.method == 'POST':
        resume_file = request.FILES.get('resume')
        cover_letter = request.POST.get('cover_letter', '')

        if not resume_file:
            messages.error(request, 'Please upload your resume.')
            return redirect('jobs:detail', pk=job_id)

        ext = os.path.splitext(resume_file.name)[1].lower()
        if ext not in ['.pdf', '.docx', '.doc']:
            messages.error(request, 'Only PDF and DOCX files are allowed.')
            return redirect('jobs:detail', pk=job_id)

        if resume_file.size > settings.FILE_UPLOAD_MAX_MEMORY_SIZE:
            messages.error(request, 'File size must be under 5MB.')
            return redirect('jobs:detail', pk=job_id)

        application = Application(
            candidate=request.user,
            job=job,
            resume=resume_file,
            cover_letter=cover_letter,
        )
        application.save()

        messages.success(request, 'Application submitted successfully! Our AI is analyzing your resume.')
        return redirect('applications:my_applications')

    return render(request, 'applications/apply.html', {'job': job})


@login_required
def my_applications(request):
    applications = Application.objects.filter(candidate=request.user).select_related('job').order_by('-applied_at')
    return render(request, 'applications/my_applications.html', {'applications': applications})


@login_required
def application_detail(request, pk):
    application = get_object_or_404(Application, pk=pk)
    if request.user != application.candidate and request.user != application.job.recruiter:
        messages.error(request, 'You are not authorized to view this application.')
        return redirect('jobs:list')
    return render(request, 'applications/application_detail.html', {'application': application})


@login_required
def update_status(request, pk):
    application = get_object_or_404(Application, pk=pk)
    if request.user != application.job.recruiter:
        return JsonResponse({'error': 'Unauthorized'}, status=403)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Application.Status.choices):
            application.status = new_status
            application.save()
            messages.success(request, f'Application status updated to {application.get_status_display()}')
        else:
            messages.error(request, 'Invalid status')
    return redirect('jobs:detail', pk=application.job.pk)

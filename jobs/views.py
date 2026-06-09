from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from .models import Job, Interview
from applications.models import Application
from .forms import JobForm, InterviewForm

@login_required
def job_list(request):
    jobs = Job.objects.filter(is_active=True)
    if request.user.is_recruiter():
        my_jobs = Job.objects.filter(recruiter=request.user)
        query = request.GET.get('q')
        if query:
            my_jobs = my_jobs.filter(
                Q(title__icontains=query) |
                Q(description__icontains=query) |
                Q(location__icontains=query) |
                Q(required_skills__icontains=query)
            )
        return render(request, 'jobs/job_list.html', {
            'my_jobs': my_jobs,
            'is_recruiter': True,
        })

    query = request.GET.get('q')
    location = request.GET.get('location')
    if query:
        jobs = jobs.filter(
            Q(title__icontains=query) |
            Q(description__icontains=query) |
            Q(required_skills__icontains=query)
        )
    if location:
        jobs = jobs.filter(location__icontains=location)

    return render(request, 'jobs/job_list.html', {
        'jobs': jobs,
        'is_recruiter': False,
    })


@login_required
def job_detail(request, pk):
    job = get_object_or_404(Job, pk=pk)
    has_applied = False
    if request.user.is_candidate():
        has_applied = Application.objects.filter(job=job, candidate=request.user).exists()
    applications = Application.objects.filter(job=job).select_related('candidate', 'candidate__candidate_profile').order_by('-ai_score')
    return render(request, 'jobs/job_detail.html', {
        'job': job,
        'has_applied': has_applied,
        'applications': applications,
    })


@login_required
def job_create(request):
    if not request.user.is_recruiter():
        messages.error(request, 'Only recruiters can create jobs.')
        return redirect('jobs:list')

    if request.method == 'POST':
        form = JobForm(request.POST, user=request.user)
        if form.is_valid():
            job = form.save(commit=False)
            job.recruiter = request.user
            job.save()
            messages.success(request, f'Job "{job.title}" created successfully!')
            return redirect('jobs:detail', pk=job.pk)
    else:
        form = JobForm(user=request.user)
    return render(request, 'jobs/job_form.html', {'form': form, 'title': 'Post a New Job'})


@login_required
def job_edit(request, pk):
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    if request.method == 'POST':
        form = JobForm(request.POST, instance=job, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Job updated successfully!')
            return redirect('jobs:detail', pk=job.pk)
    else:
        form = JobForm(instance=job, user=request.user)
    return render(request, 'jobs/job_form.html', {'form': form, 'title': 'Edit Job', 'job': job})


@login_required
def job_delete(request, pk):
    job = get_object_or_404(Job, pk=pk, recruiter=request.user)
    if request.method == 'POST':
        job.delete()
        messages.success(request, 'Job deleted successfully!')
        return redirect('jobs:list')
    return render(request, 'jobs/job_confirm_delete.html', {'job': job})


@login_required
def schedule_interview(request, application_id):
    application = get_object_or_404(Application, pk=application_id)
    if request.user != application.job.recruiter:
        messages.error(request, 'You are not authorized.')
        return redirect('jobs:list')

    if request.method == 'POST':
        form = InterviewForm(request.POST)
        if form.is_valid():
            interview = form.save(commit=False)
            interview.recruiter = request.user
            interview.job = application.job
            interview.candidate = application.candidate
            interview.save()
            application.status = 'INTERVIEW'
            application.save()
            messages.success(request, f'Interview scheduled with {application.candidate.username}')
            return redirect('jobs:detail', pk=application.job.pk)
        messages.error(request, 'Please correct the errors below.')
    else:
        form = InterviewForm()
    return render(request, 'jobs/interview_form.html', {'form': form, 'application': application})

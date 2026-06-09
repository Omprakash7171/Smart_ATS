from django.db import models
from django.conf import settings
from jobs.models import Job

class Application(models.Model):
    class Status(models.TextChoices):
        PENDING = 'PENDING', 'Pending'
        REVIEWING = 'REVIEWING', 'Reviewing'
        SHORTLISTED = 'SHORTLISTED', 'Shortlisted'
        INTERVIEW = 'INTERVIEW', 'Interview Scheduled'
        REJECTED = 'REJECTED', 'Rejected'
        ACCEPTED = 'ACCEPTED', 'Accepted'

    candidate = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='applications')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    cover_letter = models.TextField(blank=True, null=True)

    # AI Analysis
    ai_score = models.FloatField(null=True, blank=True, help_text='AI match score 0-100')
    ai_matching_skills = models.TextField(blank=True, null=True)
    ai_missing_skills = models.TextField(blank=True, null=True)
    ai_strengths = models.TextField(blank=True, null=True)
    ai_weaknesses = models.TextField(blank=True, null=True)
    ai_recommendation = models.CharField(max_length=50, blank=True, null=True)
    ai_feedback = models.TextField(blank=True, null=True)
    ai_analyzed_at = models.DateTimeField(null=True, blank=True)

    status = models.CharField(max_length=20, choices=Status.choices, default=Status.PENDING)
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'applications'
        ordering = ['-ai_score', '-applied_at']
        unique_together = ['candidate', 'job']

    def __str__(self):
        return f"{self.candidate.username} -> {self.job.title} ({self.get_status_display()})"

    def get_matching_skills_list(self):
        if self.ai_matching_skills:
            return [s.strip() for s in self.ai_matching_skills.split(',')]
        return []

    def get_missing_skills_list(self):
        if self.ai_missing_skills:
            return [s.strip() for s in self.ai_missing_skills.split(',')]
        return []

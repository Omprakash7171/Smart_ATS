from django.db import models
from django.conf import settings

class Job(models.Model):
    recruiter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='jobs')
    company = models.CharField(max_length=255, blank=True, null=True)
    title = models.CharField(max_length=255)
    location = models.CharField(max_length=255, blank=True, null=True)
    salary = models.CharField(max_length=100, blank=True, null=True, help_text='e.g. $80k-$120k')
    description = models.TextField()
    required_skills = models.TextField(blank=True, null=True, help_text='Comma-separated required skills')
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'jobs'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} - {self.company or 'No Company'}"

    def required_skills_list(self):
        if self.required_skills:
            return [s.strip() for s in self.required_skills.split(',')]
        return []

    def applicant_count(self):
        return self.applications.count()

    def average_score(self):
        scores = self.applications.exclude(ai_score__isnull=True).values_list('ai_score', flat=True)
        if scores:
            return round(sum(scores) / len(scores), 1)
        return 0


class Interview(models.Model):
    candidate = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='interviews_as_candidate')
    recruiter = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='interviews_as_recruiter')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='interviews')
    date = models.DateTimeField()
    notes = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'interviews'
        ordering = ['-date']

    def __str__(self):
        return f"Interview: {self.job.title} - {self.candidate.username}"

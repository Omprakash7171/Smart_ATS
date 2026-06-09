from django.contrib import admin
from .models import Job, Interview

@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'recruiter', 'company_name', 'location', 'salary', 'created_at', 'is_active']
    list_filter = ['is_active', 'created_at']
    search_fields = ['title', 'description', 'required_skills', 'location']
    date_hierarchy = 'created_at'

    def company_name(self, obj):
        return obj.company or '-'
    company_name.short_description = 'Company'

@admin.register(Interview)
class InterviewAdmin(admin.ModelAdmin):
    list_display = ['job_title', 'candidate_name', 'recruiter_name', 'date', 'notes']
    list_filter = ['date']
    search_fields = ['job__title', 'candidate__username', 'recruiter__username']

    def job_title(self, obj):
        return obj.job.title if obj.job else '-'
    job_title.short_description = 'Job'

    def candidate_name(self, obj):
        return obj.candidate.username if obj.candidate else '-'
    candidate_name.short_description = 'Candidate'

    def recruiter_name(self, obj):
        return obj.recruiter.username if obj.recruiter else '-'
    recruiter_name.short_description = 'Recruiter'

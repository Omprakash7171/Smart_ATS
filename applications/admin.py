from django.contrib import admin
from .models import Application

@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ['job_title', 'candidate_name', 'ai_score', 'status', 'applied_at']
    list_filter = ['status', 'applied_at']
    search_fields = ['job__title', 'candidate__username', 'candidate__email']
    date_hierarchy = 'applied_at'

    def job_title(self, obj):
        return obj.job.title if obj.job else '-'
    job_title.short_description = 'Job'

    def candidate_name(self, obj):
        return obj.candidate.username if obj.candidate else '-'
    candidate_name.short_description = 'Candidate'

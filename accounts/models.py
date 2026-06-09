from django.db import models
from django.contrib.auth.models import AbstractUser
from django.db.models.signals import post_save
from django.dispatch import receiver

class User(AbstractUser):
    class Role(models.TextChoices):
        RECRUITER = 'RECRUITER', 'Recruiter'
        CANDIDATE = 'CANDIDATE', 'Candidate'

    role = models.CharField(max_length=20, choices=Role.choices, default=Role.CANDIDATE)

    class Meta:
        db_table = 'users'

    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"

    def is_recruiter(self):
        return self.is_superuser or self.role == self.Role.RECRUITER

    def is_candidate(self):
        return not self.is_superuser and self.role == self.Role.CANDIDATE


class Company(models.Model):
    name = models.CharField(max_length=255)
    website = models.URLField(max_length=500, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'companies'
        verbose_name_plural = 'Companies'

    def __str__(self):
        return self.name


class CandidateProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='candidate_profile')
    phone = models.CharField(max_length=20, blank=True, null=True)
    education = models.TextField(blank=True, null=True)
    experience = models.IntegerField(default=0, help_text='Years of experience')
    skills = models.TextField(blank=True, null=True, help_text='Comma-separated skills')
    linkedin_url = models.URLField(max_length=500, blank=True, null=True)
    github_url = models.URLField(max_length=500, blank=True, null=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'candidate_profiles'

    def __str__(self):
        return f"{self.user.username}'s Profile"

    def skills_list(self):
        if self.skills:
            return [s.strip() for s in self.skills.split(',')]
        return []


@receiver(post_save, sender=User)
def create_candidate_profile(sender, instance, created, **kwargs):
    if created and instance.role == User.Role.CANDIDATE:
        CandidateProfile.objects.get_or_create(user=instance)

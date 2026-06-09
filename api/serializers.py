from rest_framework import serializers
from django.contrib.auth import get_user_model
from accounts.models import User, CandidateProfile, Company
from jobs.models import Job, Interview
from applications.models import Application

class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'date_joined']
        read_only_fields = ['date_joined']


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, min_length=8)

    class Meta:
        model = User
        fields = ['username', 'email', 'password', 'role']

    def create(self, validated_data):
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
            role=validated_data.get('role', User.Role.CANDIDATE),
        )
        return user


class CompanySerializer(serializers.ModelSerializer):
    class Meta:
        model = Company
        fields = '__all__'


class CandidateProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = CandidateProfile
        fields = '__all__'
        read_only_fields = ['user', 'created_at', 'updated_at']


class JobSerializer(serializers.ModelSerializer):
    recruiter_name = serializers.CharField(source='recruiter.username', read_only=True)
    company_name = serializers.CharField(source='company.name', read_only=True)
    applicant_count = serializers.SerializerMethodField()
    average_score = serializers.SerializerMethodField()

    class Meta:
        model = Job
        fields = '__all__'
        read_only_fields = ['recruiter', 'created_at', 'updated_at']

    def get_applicant_count(self, obj):
        return obj.applicant_count()

    def get_average_score(self, obj):
        return obj.average_score()


class JobCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Job
        fields = ['company', 'title', 'location', 'salary', 'description', 'required_skills']


class ApplicationSerializer(serializers.ModelSerializer):
    candidate_name = serializers.CharField(source='candidate.username', read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)
    candidate_email = serializers.EmailField(source='candidate.email', read_only=True)

    class Meta:
        model = Application
        fields = '__all__'
        read_only_fields = ['candidate', 'ai_score', 'ai_feedback', 'ai_analyzed_at', 'applied_at', 'updated_at']


class ApplicationCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Application
        fields = ['job', 'resume', 'cover_letter']

    def validate_resume(self, value):
        import os
        ext = os.path.splitext(value.name)[1].lower()
        if ext not in ['.pdf', '.docx', '.doc']:
            raise serializers.ValidationError('Only PDF and DOCX files are allowed.')
        if value.size > 5 * 1024 * 1024:
            raise serializers.ValidationError('File size must be under 5MB.')
        return value


class InterviewSerializer(serializers.ModelSerializer):
    candidate_name = serializers.CharField(source='candidate.username', read_only=True)
    recruiter_name = serializers.CharField(source='recruiter.username', read_only=True)
    job_title = serializers.CharField(source='job.title', read_only=True)

    class Meta:
        model = Interview
        fields = '__all__'
        read_only_fields = ['recruiter', 'created_at']

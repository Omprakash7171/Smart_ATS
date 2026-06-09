from rest_framework import viewsets, generics, permissions, status, filters
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import AllowAny, IsAuthenticated
from django_filters.rest_framework import DjangoFilterBackend

from django.contrib.auth import get_user_model
from accounts.models import User, CandidateProfile, Company
from jobs.models import Job, Interview
from applications.models import Application
from .serializers import (
    UserSerializer, RegisterSerializer, CompanySerializer,
    CandidateProfileSerializer, JobSerializer, JobCreateSerializer,
    ApplicationSerializer, ApplicationCreateSerializer, InterviewSerializer,
)
from .permissions import IsRecruiter, IsOwnerOrRecruiter

User = get_user_model()


class RegisterView(generics.CreateAPIView):
    queryset = User.objects.all()
    permission_classes = [AllowAny]
    serializer_class = RegisterSerializer


class UserViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['username', 'email']

    @action(detail=False, methods=['get', 'patch'])
    def me(self, request):
        if request.method == 'GET':
            return Response(UserSerializer(request.user).data)
        serializer = UserSerializer(request.user, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)


class CandidateProfileViewSet(viewsets.ModelViewSet):
    queryset = CandidateProfile.objects.all()
    serializer_class = CandidateProfileSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        if self.request.user.is_recruiter():
            return CandidateProfile.objects.all()
        return CandidateProfile.objects.filter(user=self.request.user)

    @action(detail=False, methods=['get', 'put', 'patch'])
    def my_profile(self, request):
        profile, created = CandidateProfile.objects.get_or_create(user=request.user)
        if request.method == 'GET':
            return Response(CandidateProfileSerializer(profile).data)
        serializer = CandidateProfileSerializer(profile, data=request.data, partial=request.method == 'PATCH')
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)


class CompanyViewSet(viewsets.ModelViewSet):
    queryset = Company.objects.all()
    serializer_class = CompanySerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['name']


class JobViewSet(viewsets.ModelViewSet):
    queryset = Job.objects.filter(is_active=True)
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['location', 'is_active']
    search_fields = ['title', 'description', 'required_skills']
    ordering_fields = ['created_at', 'salary']

    def get_serializer_class(self):
        if self.action in ('create', 'update', 'partial_update'):
            return JobCreateSerializer
        return JobSerializer

    def perform_create(self, serializer):
        serializer.save(recruiter=self.request.user)

    def get_queryset(self):
        if self.request.user.is_recruiter():
            return Job.objects.filter(recruiter=self.request.user)
        return Job.objects.filter(is_active=True)

    @action(detail=True, methods=['get'])
    def applications(self, request, pk=None):
        job = self.get_object()
        apps = Application.objects.filter(job=job).order_by('-ai_score')
        page = self.paginate_queryset(apps)
        if page is not None:
            serializer = ApplicationSerializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        return Response(ApplicationSerializer(apps, many=True).data)


class ApplicationViewSet(viewsets.ModelViewSet):
    queryset = Application.objects.all()
    filter_backends = [DjangoFilterBackend, filters.SearchFilter, filters.OrderingFilter]
    filterset_fields = ['status', 'job']
    search_fields = ['candidate__username', 'job__title']
    ordering_fields = ['ai_score', 'applied_at']

    def get_serializer_class(self):
        if self.action == 'create':
            return ApplicationCreateSerializer
        return ApplicationSerializer

    def perform_create(self, serializer):
        serializer.save(candidate=self.request.user)

    def get_queryset(self):
        user = self.request.user
        if user.is_recruiter():
            return Application.objects.filter(job__recruiter=user)
        return Application.objects.filter(candidate=user)

    @action(detail=True, methods=['post'])
    def update_status(self, request, pk=None):
        application = self.get_object()
        if request.user != application.job.recruiter:
            return Response({'error': 'Only the job recruiter can update status'}, status=403)
        new_status = request.data.get('status')
        if new_status not in dict(Application.Status.choices):
            return Response({'error': 'Invalid status'}, status=400)
        application.status = new_status
        application.save()
        return Response(ApplicationSerializer(application).data)


class InterviewViewSet(viewsets.ModelViewSet):
    queryset = Interview.objects.all()
    serializer_class = InterviewSerializer
    filter_backends = [DjangoFilterBackend, filters.SearchFilter]
    filterset_fields = ['job', 'date']
    search_fields = ['candidate__username', 'job__title']

    def get_queryset(self):
        user = self.request.user
        if user.is_recruiter():
            return Interview.objects.filter(recruiter=user)
        return Interview.objects.filter(candidate=user)

    def perform_create(self, serializer):
        serializer.save(recruiter=self.request.user)

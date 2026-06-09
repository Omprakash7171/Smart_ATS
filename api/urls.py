from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView
from . import views

router = DefaultRouter()
router.register(r'users', views.UserViewSet)
router.register(r'profiles', views.CandidateProfileViewSet)
router.register(r'companies', views.CompanyViewSet)
router.register(r'jobs', views.JobViewSet)
router.register(r'applications', views.ApplicationViewSet)
router.register(r'interviews', views.InterviewViewSet)

urlpatterns = [
    path('auth/register/', views.RegisterView.as_view(), name='api_register'),
    path('auth/login/', TokenObtainPairView.as_view(), name='api_token_obtain'),
    path('auth/refresh/', TokenRefreshView.as_view(), name='api_token_refresh'),
    path('', include(router.urls)),
]

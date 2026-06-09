from django.urls import path
from . import views

app_name = 'jobs'

urlpatterns = [
    path('jobs/', views.job_list, name='list'),
    path('jobs/create/', views.job_create, name='create'),
    path('jobs/<int:pk>/', views.job_detail, name='detail'),
    path('jobs/<int:pk>/edit/', views.job_edit, name='edit'),
    path('jobs/<int:pk>/delete/', views.job_delete, name='delete'),
    path('interviews/schedule/<int:application_id>/', views.schedule_interview, name='schedule_interview'),
]

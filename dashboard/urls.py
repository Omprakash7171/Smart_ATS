from django.urls import path
from . import views

app_name = 'dashboard'

urlpatterns = [
    path('dashboard/', views.home, name='home'),
    path('dashboard/analytics/data/', views.analytics_data, name='analytics_data'),
]

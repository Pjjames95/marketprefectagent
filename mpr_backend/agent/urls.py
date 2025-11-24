from django.urls import path
from . import views

urlpatterns = [
    path('health/', views.agent_health_check, name='agent-health'),
    path('logs/', views.request_logs, name='request-logs'),
]
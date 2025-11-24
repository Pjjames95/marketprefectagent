from django.urls import path
from . import views

urlpatterns = [
    path('summarize/', views.summarize_report, name='summarize-report'),
    path('company/<str:symbol>/reports/', views.company_reports, name='company-reports'),
    path('company/<int:summary_id>/latest-summary/', views.report_summary_detail, name='latest-company-summary'),
    path('summary/<str:symbol>/', views.latest_company_summary, name='report-summary-detail'),
]

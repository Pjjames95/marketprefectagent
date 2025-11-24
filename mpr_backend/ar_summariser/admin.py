from django.contrib import admin

# Register your models here.
from .models import CompanyReport, ReportSummary

@admin.register(CompanyReport)
class CompanyReportAdmin(admin.ModelAdmin):
    list_display = ['company', 'report_type', 'fiscal_year', 'report_date', 'is_processed', 'created_at']
    list_filter = ['report_type', 'is_processed', 'report_date', 'created_at']
    search_fields = ['company__symbol', 'company__name', 'fiscal_year']
    readonly_fields = ['created_at', 'processed_at']
    list_editable = ['is_processed']
    list_per_page = 50
    
    fieldsets = (
        ('Report Info', {
            'fields': ('company', 'report_type', 'fiscal_year', 'report_date')
        }),
        ('Report Sources', {
            'fields': ('report_url', 'pdf_file')
        }),
        ('Content Processing', {
            'fields': ('extracted_text', 'is_processed', 'processed_at')
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        })
    )
    
    def process_report(self, request, queryset):
        """Admin action to process selected reports"""
        for report in queryset:
            if not report.is_processed:
                # Trigger text extraction and AI analysis
                # This would call your processing functions
                report.is_processed = True
                report.save()
        self.message_user(request, f"Processed {queryset.count()} reports")
    process_report.short_description = "Process selected reports"
    
    actions = [process_report]

@admin.register(ReportSummary)
class ReportSummaryAdmin(admin.ModelAdmin):
    list_display = ['company_report', 'investment_rating', 'confidence_score', 'risk_level', 'is_current', 'created_at']
    list_filter = ['investment_rating', 'risk_level', 'is_current', 'created_at']
    search_fields = ['company_report__company__symbol', 'company_report__company__name', 'executive_summary']
    readonly_fields = ['created_at']
    list_editable = ['is_current']
    list_per_page = 50
    
    fieldsets = (
        ('Report Reference', {
            'fields': ('company_report',)
        }),
        ('Executive Summary', {
            'fields': ('executive_summary', 'investment_rating')
        }),
        ('Financial Metrics', {
            'fields': ('financial_metrics', 'growth_metrics', 'valuation_metrics'),
            'classes': ('collapse',)
        }),
        ('Risk Analysis', {
            'fields': ('risk_factors', 'risk_level')
        }),
        ('Growth Insights', {
            'fields': ('growth_catalysts', 'competitive_analysis', 'industry_outlook'),
            'classes': ('collapse',)
        }),
        ('AI Analysis', {
            'fields': ('ai_analysis', 'confidence_score')
        }),
        ('Metadata', {
            'fields': ('ai_model_used', 'summary_version', 'is_current'),
            'classes': ('collapse',)
        })
    )
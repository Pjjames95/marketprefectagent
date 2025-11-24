from django.db import models

# Create your models here.
from django.utils import timezone
from stocks_analyser.models import Stock

class CompanyReport(models.Model):
    """Company annual/semi-annual reports"""
    REPORT_TYPES = [
        ('annual', 'Annual Report'),
        ('interim', 'Interim Report'),
        ('quarterly', 'Quarterly Report'),
    ]
    
    company = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='reports')
    report_type = models.CharField(max_length=10, choices=REPORT_TYPES)
    fiscal_year = models.CharField(max_length=10)  # e.g., "2023", "2023-24"(financial year)
    report_date = models.DateField()
    
    """Report Files/URLs( this part handles the report in a variety of smart ways, so if the user has the file with them,
    they can upload it directly and it will be extracted for analsis, extraction only happens once and the data is stored. If the user has a link
    to the report then the link is used to get the report for analysis and if the text had already been extracted, then the data is provided to the user
    without making a single AI call)"""
    
    report_url = models.URLField(blank=True, null=True)
    pdf_file = models.FileField(upload_to='reports/', blank=True, null=True)
    extracted_text = models.TextField(blank=True, null=True)  # For AI analysis
    
    # Metadata
    is_processed = models.BooleanField(default=False)
    processed_at = models.DateTimeField(blank=True, null=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        unique_together = ['company', 'report_type', 'fiscal_year']
        ordering = ['-report_date']
    
    def __str__(self):
        return f"{self.company.symbol} {self.report_type} Report {self.fiscal_year}"

class ReportSummary(models.Model):
    """AI-generated summaries of financial reports"""
    company_report = models.ForeignKey(CompanyReport, on_delete=models.CASCADE, related_name='summaries')
    
    # Executive Summary
    executive_summary = models.TextField()
    investment_rating = models.CharField(max_length=20)  # STRONG_BUY, BUY, HOLD, SELL, STRONG_SELL
    
    # Key Metrics (stored as JSON for flexibility)
    financial_metrics = models.JSONField(default=dict)
    growth_metrics = models.JSONField(default=dict)
    valuation_metrics = models.JSONField(default=dict)
    
    # Risk Analysis
    risk_factors = models.JSONField(default=list)
    risk_level = models.CharField(max_length=20, default='Medium')
    
    # AI Insights
    growth_catalysts = models.JSONField(default=list)
    competitive_analysis = models.TextField(blank=True, null=True)
    industry_outlook = models.TextField(blank=True, null=True)
    
    # Technical Analysis
    ai_analysis = models.TextField()
    confidence_score = models.IntegerField(default=0)  # 0-100
    
    # Metadata
    ai_model_used = models.CharField(max_length=50, default='gemini-pro')
    summary_version = models.CharField(max_length=10, default='1.0')
    is_current = models.BooleanField(default=True)
    
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name_plural = "Report summaries"
    
    def __str__(self):
        return f"Summary for {self.company_report}"

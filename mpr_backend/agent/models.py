from django.db import models
from django.utils import timezone

class AIRequestLog(models.Model):
    """Log all AI agent requests for monitoring and analytics"""
    REQUEST_TYPES = [
        ('stocks_analyser', 'Stock Analysis'),
        ('ar_summariser', 'Report Summary'),
        ('financial_plannner', 'Financial Plan'),
    ]
    
    request_type = models.CharField(max_length=20, choices=REQUEST_TYPES)
    input_data = models.JSONField()  
    output_data = models.JSONField()
    symbol = models.CharField(max_length=10, blank=True, null=True)  
    company = models.CharField(max_length=100, blank=True, null=True)
    user_id = models.CharField(max_length=100, blank=True, null=True)  
    tokens_used = models.IntegerField(default=0)
    response_time = models.FloatField(default=0)  
    success = models.BooleanField(default=True)
    error_message = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(default=timezone.now)
    
    class Meta:
        indexes = [
            models.Index(fields=['request_type', 'created_at']),
            models.Index(fields=['symbol', 'created_at']),
            models.Index(fields=['created_at']),
        ]
    
    def __str__(self):
        return f"{self.request_type} - {self.symbol or self.company} - {self.created_at}"

class CachedAnalysis(models.Model):
    """Cache AI analyses to reduce API calls and costs"""
    cache_key = models.CharField(max_length=255, unique=True)
    analysis_data = models.JSONField()
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(default=timezone.now)
    
    def __str__(self):
        return f"Cached: {self.cache_key}"

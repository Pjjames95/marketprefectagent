from django.contrib import admin

# Register your models here.
from .models import AIRequestLog, CachedAnalysis

@admin.register(AIRequestLog)
class AIRequestLogAdmin(admin.ModelAdmin):
    list_display = ['request_type', 'symbol', 'company', 'success', 'response_time', 'created_at']
    list_filter = ['request_type', 'success', 'created_at']
    search_fields = ['symbol', 'company', 'error_message']
    readonly_fields = ['created_at', 'response_time', 'tokens_used']
    list_per_page = 50
    
    fieldsets = (
        ('Request Info', {
            'fields': ('request_type', 'symbol', 'company', 'user_id')
        }),
        ('AI Response', {
            'fields': ('success', 'response_time', 'tokens_used', 'error_message')
        }),
        ('Data', {
            'fields': ('input_data', 'output_data'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        })
    )

@admin.register(CachedAnalysis)
class CachedAnalysisAdmin(admin.ModelAdmin):
    list_display = ['cache_key', 'expires_at', 'created_at', 'is_expired']
    list_filter = ['expires_at', 'created_at']
    search_fields = ['cache_key']
    readonly_fields = ['created_at']
    
    def is_expired(self, obj):
        from django.utils import timezone
        return obj.expires_at < timezone.now()
    is_expired.boolean = True
    is_expired.short_description = 'Expired'

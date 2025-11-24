from django.contrib import admin

# Register your models here.
from .models import Stock, StockData, StockAnalysis, TechnicalIndicator, NSEStock

@admin.register(Stock)
class StockAdmin(admin.ModelAdmin):
    list_display = ['symbol', 'name', 'sector', 'industry', 'is_active', 'created_at']
    list_filter = ['sector', 'industry', 'is_active', 'created_at']
    search_fields = ['symbol', 'name', 'sector']
    list_editable = ['is_active']
    readonly_fields = ['created_at', 'updated_at']
    list_per_page = 50

@admin.register(StockData)
class StockDataAdmin(admin.ModelAdmin):
    list_display = ['stock', 'date', 'close_price', 'volume', 'price_change', 'percent_change']
    list_filter = ['stock', 'date']
    search_fields = ['stock__symbol', 'stock__name']
    readonly_fields = ['date']
    list_per_page = 100
    
    def price_change(self, obj):
        if obj.open_price and obj.close_price:
            return round(obj.close_price - obj.open_price, 2)
        return 0
    price_change.short_description = 'Change'
    
    def percent_change(self, obj):
        if obj.open_price and obj.close_price:
            return f"{((obj.close_price - obj.open_price) / obj.open_price * 100):.2f}%"
        return "0%"
    percent_change.short_description = 'Change %'

@admin.register(StockAnalysis)
class StockAnalysisAdmin(admin.ModelAdmin):
    list_display = ['stock', 'analysis_date', 'recommendation', 'confidence_score', 'risk_level', 'is_active']
    list_filter = ['recommendation', 'risk_level', 'is_active', 'analysis_date', 'timeframe']
    search_fields = ['stock__symbol', 'stock__name', 'technical_analysis']
    readonly_fields = ['analysis_date']
    list_editable = ['is_active']
    list_per_page = 50
    
    fieldsets = (
        ('Stock Info', {
            'fields': ('stock', 'timeframe', 'analysis_date')
        }),
        ('AI Analysis', {
            'fields': ('technical_analysis', 'sentiment', 'risk_level')
        }),
        ('Recommendation', {
            'fields': ('recommendation', 'confidence_score')
        }),
        ('Price Levels', {
            'fields': ('support_level', 'resistance_level', 'price_target', 'stop_loss')
        }),
        ('Metadata', {
            'fields': ('ai_model_used', 'is_active'),
            'classes': ('collapse',)
        })
    )

@admin.register(TechnicalIndicator)
class TechnicalIndicatorAdmin(admin.ModelAdmin):
    list_display = ['stock', 'date', 'indicator_type', 'value', 'signal']
    list_filter = ['indicator_type', 'signal', 'date']
    search_fields = ['stock__symbol', 'stock__name']
    readonly_fields = ['date']
    list_per_page = 100

@admin.register(NSEStock)
class NSEStockAdmin(admin.ModelAdmin):
    list_display = ['symbol', 'name', 'sector', 'is_active', 'market_cap', 'listed_date']
    list_filter = ['sector', 'is_active']
    search_fields = ['symbol', 'name']
    list_editable = ['is_active']
    ordering = ['symbol']
    
    fieldsets = (
        ('Basic Information', {
            'fields': ('symbol', 'name', 'sector', 'is_active')
        }),
        ('Additional Information', {
            'fields': ('market_cap', 'listed_date', 'description'),
            'classes': ('collapse',)
        }),
    )
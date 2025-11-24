from django.contrib import admin

# Register your models here.
from .models import FinancialGoal, InvestmentPlan

@admin.register(FinancialGoal)
class FinancialGoalAdmin(admin.ModelAdmin):
    list_display = ['goal_name', 'user_session', 'goal_type', 'goal_amount', 'timeframe', 'risk_tolerance', 'monthly_investment', 'created_at']
    list_filter = ['goal_type', 'risk_tolerance', 'created_at']
    search_fields = ['goal_name', 'user_session']
    readonly_fields = ['goal_id', 'created_at', 'updated_at']
    list_per_page = 50
    
    fieldsets = (
        ('Goal Identification', {
            'fields': ('goal_id', 'goal_name', 'user_session')
        }),
        ('User Profile', {
            'fields': ('age', 'monthly_income', 'current_savings')
        }),
        ('Goal Details', {
            'fields': ('goal_type', 'goal_amount', 'timeframe', 'risk_tolerance')
        }),
        ('Calculated Results', {
            'fields': ('monthly_investment', 'future_goal_amount', 'inflation_adjustment')
        }),
        ('AI Recommendations', {
            'fields': ('asset_allocation', 'recommendations', 'risk_assessment'),
            'classes': ('collapse',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        })
    )

@admin.register(InvestmentPlan)
class InvestmentPlanAdmin(admin.ModelAdmin):
    list_display = ['financial_goal', 'expected_return_rate', 'total_investment_needed', 'expected_returns', 'created_at']
    list_filter = ['expected_return_rate', 'created_at']
    search_fields = ['financial_goal__goal_name']
    readonly_fields = ['created_at']
    
    fieldsets = (
        ('Goal Reference', {
            'fields': ('financial_goal',)
        }),
        ('Investment Strategy', {
            'fields': ('expected_return_rate', 'total_investment_needed', 'expected_returns')
        }),
        ('Asset Allocation', {
            'fields': ('equity_percentage', 'fixed_income_percentage', 'real_estate_percentage', 'commodities_percentage')
        }),
        ('Investment Options', {
            'fields': ('suggested_investments',),
            'classes': ('collapse',)
        })
    )
    
    def total_allocation(self, obj):
        return f"{obj.equity_percentage + obj.fixed_income_percentage + obj.real_estate_percentage + obj.commodities_percentage}%"
    total_allocation.short_description = 'Total Allocation'

from rest_framework import serializers
from .models import FinancialGoal, InvestmentPlan

class FinancialGoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialGoal
        fields = [
            'goal_id', 'goal_name', 'user_session', 'age', 'monthly_income',
            'current_savings', 'goal_type', 'goal_amount', 'timeframe',
            'risk_tolerance', 'monthly_investment', 'future_goal_amount',
            'inflation_adjustment', 'asset_allocation', 'recommendations',
            'risk_assessment', 'created_at'
        ]
        read_only_fields = ['goal_id', 'created_at']

class InvestmentPlanSerializer(serializers.ModelSerializer):
    goal_name = serializers.CharField(source='financial_goal.goal_name', read_only=True)
    
    class Meta:
        model = InvestmentPlan
        fields = [
            'id', 'goal_name', 'expected_return_rate', 'total_investment_needed',
            'expected_returns', 'equity_percentage', 'fixed_income_percentage',
            'real_estate_percentage', 'commodities_percentage', 'suggested_investments',
            'created_at'
        ]
        read_only_fields = ['created_at']

class FinancialPlanRequestSerializer(serializers.Serializer):
    goal_name = serializers.CharField(max_length=200, required=True)
    age = serializers.IntegerField(min_value=18, max_value=100)
    monthly_income = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0, coerce_to_string=True)
    goal_amount = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0, coerce_to_string=True)
    timeframe = serializers.IntegerField(min_value=1, max_value=50)
    risk_tolerance = serializers.ChoiceField(
        choices=[('conservative', 'Conservative'), ('moderate', 'Moderate'), ('aggressive', 'Aggressive')]
    )
    current_savings = serializers.DecimalField(max_digits=12, decimal_places=2, min_value=0, default=0)
    user_session = serializers.CharField(required=False, allow_blank=True)

    def validate(self, data):
        """Additional validation"""
        if data['age'] + data['timeframe'] > 100:
            raise serializers.ValidationError("Timeframe extends beyond reasonable age limit")
        return data
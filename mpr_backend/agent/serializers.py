from rest_framework import serializers
from .models import AIRequestLog

class AIRequestLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIRequestLog
        fields = [
            'id', 'request_type', 'symbol', 'company', 'success', 
            'response_time', 'tokens_used', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']

class AIAnalysisRequestSerializer(serializers.Serializer):
    """Base serializer for AI analysis requests"""
    request_type = serializers.CharField(max_length=20)
    
    def validate_request_type(self, value):
        valid_types = ['stock_analysis', 'report_summary', 'financial_plan']
        if value not in valid_types:
            raise serializers.ValidationError(f"Request type must be one of {valid_types}")
        return value
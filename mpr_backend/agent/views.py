from django.shortcuts import render

# Create your views here.
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.core.cache import cache
from .models import AIRequestLog, CachedAnalysis
from .core import MarketPrefectAgent
import hashlib
import json

# Initializing the AI agent
market_agent = MarketPrefectAgent()

@api_view(['GET'])
def agent_health_check(request):
    """Check if AI agent is working"""
    try:
        test_analysis = market_agent.analyze_stock("TEST")
        return Response({
            'status': 'healthy',
            'agent': 'MarketPrefectAgent',
            'timestamp': timezone.now(),
            'test_result': 'AI agent responding correctly'
        })
    except Exception as e:
        return Response({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': timezone.now()
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def request_logs(request):
    """Get recent AI request logs (for monitoring)"""
    logs = AIRequestLog.objects.all().order_by('-created_at')[:50]
    from .serializers import AIRequestLogSerializer
    serializer = AIRequestLogSerializer(logs, many=True)
    return Response({
        'logs': serializer.data,
        'total_count': AIRequestLog.objects.count()
    })

def create_cache_key(request_data):
    """Create unique cache key from request data"""
    data_str = json.dumps(request_data, sort_keys=True)
    return f"ai_analysis_{hashlib.md5(data_str.encode()).hexdigest()}"

def log_ai_request(request_type, input_data, output_data, symbol=None, company=None, success=True, error_message=None, response_time=0):
    """Helper function to log AI requests"""
    AIRequestLog.objects.create(
        request_type=request_type,
        input_data=input_data,
        output_data=output_data,
        symbol=symbol,
        company=company,
        success=success,
        error_message=error_message,
        response_time=response_time
    )
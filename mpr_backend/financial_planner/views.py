from django.shortcuts import render, get_object_or_404

# Create your views here.
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.core.cache import cache
from agent.core import market_agent
from agent.views import create_cache_key, log_ai_request
from .models import FinancialGoal, InvestmentPlan
from .serializers import (
    FinancialGoalSerializer, InvestmentPlanSerializer,
    FinancialPlanRequestSerializer
)
import json
from decimal import Decimal
import hashlib

import json
import hashlib
from decimal import Decimal
from django.core.cache import cache
from django.utils import timezone
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status

# Moved create_cache_key function OUTSIDE the view function
def create_cache_key(request_data):
    """Create cache key from request data, handling Decimal objects"""
    
    def convert_decimals(obj):
        """Convert Decimal objects to float for JSON serialization"""
        if isinstance(obj, dict):
            return {k: convert_decimals(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [convert_decimals(v) for v in obj]
        elif isinstance(obj, Decimal):
            return float(obj)
        else:
            return obj
    
    # Convert any Decimal values before JSON serialization
    serializable_data = convert_decimals(request_data)
    data_str = json.dumps(serializable_data, sort_keys=True)
    return f"financial_plan_{hashlib.md5(data_str.encode()).hexdigest()}"

# HELPER FUNCTION (also outside the view)
def convert_decimals_to_float(obj):
    """Recursively convert Decimal objects to float"""
    if isinstance(obj, dict):
        return {k: convert_decimals_to_float(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_decimals_to_float(v) for v in obj]
    elif hasattr(obj, 'to_eng_string'):  # Check if it's a Decimal
        return float(obj)
    else:
        return obj

@api_view(['POST'])
def generate_financial_plan(request):
    """Generate AI-powered financial plan"""
    serializer = FinancialPlanRequestSerializer(data=request.data)
    
    if not serializer.is_valid():
        return Response({
            'success': False,
            'error': serializer.errors,
            'timestamp': timezone.now()
        }, status=status.HTTP_400_BAD_REQUEST)
    
    user_data = serializer.validated_data
    
    # Check cache
    cache_key = create_cache_key(user_data)
    cached_plan = cache.get(cache_key)
    
    if cached_plan:
        return Response({
            'success': True,
            'data': cached_plan,
            'cached': True,
            'timestamp': timezone.now()
        })
    
    try:
        start_time = timezone.now()
        
        # Generate plan using AI agent - PASS ORIGINAL user_data (with Decimals)
        plan_data = market_agent.generate_financial_plan(user_data)
        
        # CONVERT DECIMAL VALUES TO FLOAT AFTER getting plan_data from AI agent
        plan_data = convert_decimals_to_float(plan_data)
        
        # Calculate response time
        response_time = (timezone.now() - start_time).total_seconds()
        
        # Log the request - CONVERT BOTH input and output data
        log_ai_request(
            request_type='financial_plan',
            input_data=convert_decimals_to_float(user_data),  # Convert for logging
            output_data=plan_data,  # Already converted
            success=True,
            response_time=response_time
        )
        
        # Save financial goal to database - use original user_data (with Decimals)
        financial_goal = FinancialGoal.objects.create(
            goal_name=user_data['goal_name'],
            user_session=user_data.get('user_session', ''),
            age=user_data['age'],
            monthly_income=user_data['monthly_income'],  # Decimal
            current_savings=user_data['current_savings'],  # Decimal
            goal_type=user_data.get('goal_type', 'medium'),
            goal_amount=user_data['goal_amount'],  # Decimal
            timeframe=user_data['timeframe'],
            risk_tolerance=user_data['risk_tolerance'],
            monthly_investment=plan_data.get('calculated_monthly_investment', 0),
            future_goal_amount=plan_data.get('calculated_future_goal', 0),
            inflation_adjustment=plan_data.get('calculated_future_goal', 0) - float(user_data['goal_amount']),  # Convert to float for calculation
            asset_allocation=plan_data.get('asset_allocation', []),
            recommendations=plan_data.get('recommendations', []),
            risk_assessment=plan_data.get('risk_assessment', '')
        )
        
        # Create investment plan if asset allocation data is available
        if plan_data.get('asset_allocation'):
            investment_plan = InvestmentPlan.objects.create(
                financial_goal=financial_goal,
                expected_return_rate=user_data.get('expected_return', 10.0),
                total_investment_needed=plan_data.get('total_investment', 0),
                expected_returns=plan_data.get('expected_returns', 0),
                equity_percentage=sum(item.get('percentage', 0) for item in plan_data.get('asset_allocation', []) 
                                    if 'equity' in item.get('assetClass', '').lower() or 'stock' in item.get('assetClass', '').lower()),
                fixed_income_percentage=sum(item.get('percentage', 0) for item in plan_data.get('asset_allocation', []) 
                                          if 'fixed' in item.get('assetClass', '').lower() or 'bond' in item.get('assetClass', '').lower()),
                real_estate_percentage=sum(item.get('percentage', 0) for item in plan_data.get('asset_allocation', []) 
                                          if 'real' in item.get('assetClass', '').lower() or 'property' in item.get('assetClass', '').lower()),
                commodities_percentage=sum(item.get('percentage', 0) for item in plan_data.get('asset_allocation', []) 
                                         if 'commodity' in item.get('assetClass', '').lower() or 'gold' in item.get('assetClass', '').lower()),
                suggested_investments=plan_data.get('asset_allocation', [])
            )
            plan_data['investment_plan_id'] = investment_plan.id
        
        # Add goal ID to response
        plan_data['goal_id'] = str(financial_goal.goal_id)
        
        # Cache for 30 minutes (1800 seconds)
        cache.set(cache_key, plan_data, 1800)
        
        return Response({
            'success': True,
            'data': plan_data,
            'goal_id': str(financial_goal.goal_id),
            'response_time': response_time,
            'timestamp': timezone.now()
        })
        
    except Exception as e:
        # Log error - CONVERT INPUT DATA
        log_ai_request(
            request_type='financial_plan',
            input_data=convert_decimals_to_float(user_data),  # Convert for logging
            output_data={},
            success=False,
            error_message=str(e),
            response_time=0
        )
        
        return Response({
            'success': False,
            'error': f"Financial planning failed: {str(e)}",
            'timestamp': timezone.now()
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    

@api_view(['GET'])
def get_financial_plan(request, goal_id):
    """Retrieve a specific financial plan"""
    financial_goal = get_object_or_404(FinancialGoal, goal_id=goal_id)
    
    goal_serializer = FinancialGoalSerializer(financial_goal)
    
    response_data = {
        'success': True,
        'financial_goal': goal_serializer.data
    }
    
    # Include investment plan if exists
    try:
        investment_plan = InvestmentPlan.objects.get(financial_goal=financial_goal)
        investment_serializer = InvestmentPlanSerializer(investment_plan)
        response_data['investment_plan'] = investment_serializer.data
    except InvestmentPlan.DoesNotExist:
        response_data['investment_plan'] = None
    
    return Response(response_data)

@api_view(['GET'])
def user_financial_plans(request, user_session):
    """Get all financial plans for a user session"""
    plans = FinancialGoal.objects.filter(user_session=user_session).order_by('-created_at')
    serializer = FinancialGoalSerializer(plans, many=True)
    
    return Response({
        'success': True,
        'count': plans.count(),
        'plans': serializer.data
    })
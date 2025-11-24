"""
URL configuration for mpr_backend project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.http import JsonResponse

def api_root(request):
    """API root endpoint with documentation"""
    return JsonResponse({
        'message': 'MarketPrefect API',
        'version': '1.0.0',
        'endpoints': {
            'admin': '/admin/',
            'api_docs': {
                'stocks_analyser': {
                    'stock-list': 'GET /api/stocks_analyser/stocks',
                    'live-market-data': 'GET /api/stocks_analyser/market-data',
                    'analyze-stock': 'POST /api/stocks_analyser/analyze/',
                    'analysis-history': 'GET /api/stocks_analyser/analysis-history/',
                    'stock-detail': 'GET /api/stocks_analyser/stock/{symbol}/',
                    'bulk-analyze': 'POST /api/stocks_analyser/bulk-analyze/',
                    'debug-scraping': 'GET /api/stocks_analyser/debug-scraping/{symbol}/',
                    'market-summary': 'GET /api/stocks_analyser/market-summary/',                    
                },
                'financial_planner': {
                    'generate_plan': 'POST /api/financial_planner/generate-plan/',
                    'get_plan': 'GET /api/financial_planner/plan/{goal_id}/',
                    'user_plans': 'GET /api/financial_planner/user-plans/{user_session}/'
                },
                'ar_summariser': {
                    'summarize_report': 'POST /api/ar_summariser/summarize/',
                    'company_reports': 'GET /api/ar_summariser/company/{symbol}/reports',
                    'report_summary': 'GET /api/ar_summariser/company/{summary_id}/latest-summary',
                    'latest_summary': 'GET /api/ar_summariser/summary/{symbol}/'
                },
                'agent': {
                    'health_check': 'GET /api/agent/health/',
                    'request_logs': 'GET /api/agent/logs/'
                }
            }
        }
    })

def health_check(request):
    """Health check endpoint for deployment monitoring"""
    return JsonResponse({
        'status': 'healthy',
        'service': 'MarketPrefect Backend',
        'timestamp': '2024-01-15T10:00:00Z' 
    })

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', api_root, name='api-root'),
    path('health/', health_check, name='health-check'),
    path('api/stocks_analyser/', include('stocks_analyser.urls')),
    path('api/financial_planner/', include('financial_planner.urls')),
    path('api/ar_summariser/', include('ar_summariser.urls')),
    path('api/agent/', include('agent.urls')),
]
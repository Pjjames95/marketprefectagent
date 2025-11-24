from django.urls import path
from . import views

urlpatterns = [
    path('stocks/', views.stock_list, name='stock-list'),
    path('analyze/', views.analyze_stock, name='analyze-stock'),
    path('market-data/', views.live_market_data, name='live-market-data'),
    path('analysis-history/', views.stock_analysis_history, name='analysis-history'),
    path('stock/<str:symbol>/', views.get_stock_detail, name='stock-detail'),
    path('bulk-analyze/', views.bulk_analyze_stocks, name='bulk-analyze'),
    path('debug-scraping/<str:symbol>/', views.debug_afx_scraping, name='debug-scraping'),
    path('market-summary/', views.market_summary, name='market-summary'),
]



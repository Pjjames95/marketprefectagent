import re
from bs4 import BeautifulSoup
from django.shortcuts import get_object_or_404
import requests
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.core.cache import cache
from .services.nse_scraper import NSEScraper
from agent.core import market_agent
from agent.views import create_cache_key, log_ai_request
import logging
from .models import NSEStock, Stock, StockData, StockAnalysis, TechnicalIndicator, FinancialTimesRawData
from .serializers import (
    StockSerializer, StockDataSerializer, StockAnalysisSerializer,
    StockAnalysisRequestSerializer, TechnicalIndicatorSerializer, FinancialTimesRawDataSerializer
)

logger = logging.getLogger(__name__)
nse_scraper = NSEScraper()

@api_view(['GET'])
def stock_list(request):
    """Get list of available Kenyan stocks"""
    try:
        # Try to get real data from AFX API
        all_stocks_data = market_agent.get_all_stocks()
        
        if all_stocks_data.get('success'):
            # Return real data from API
            return Response({
                'success': True,
                'data': all_stocks_data.get('data', []),
                'count': len(all_stocks_data.get('data', [])),
                'source': all_stocks_data.get('source', 'AFX Kwayisi API'),
                'timestamp': timezone.now()
            })
        else:
            # Fallback to predefined list
            return Response({
                'success': True,
                'message': 'Stocks Analyser API - Use POST /api/stocks_analyser/analyze/ for analysis',
                'available_symbols': ['SCOM', 'EQTY', 'KCB', 'COOP', 'EABL', 'ABSA', 'NCBA', 'DTK', 'SCBK', 'BBK'],
                'source': 'Fallback Data',
                'timestamp': timezone.now()
            })
    except Exception as e:
        logger.error(f"Stock list error: {e}")
        return Response({
            'success': False,
            'error': f'Failed to fetch stock list: {str(e)}',
            'timestamp': timezone.now()
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def analyze_stock(request):  
    """Analyze stock using AFX Kwayisi Website Scraping + AI"""
    try:
        symbol = request.data.get('symbol')
        
        if not symbol:
            return Response({
                'success': False,
                'error': 'Symbol parameter is required'
            }, status=status.HTTP_400_BAD_REQUEST)

        symbol = symbol.upper()
        timeframe = request.data.get('timeframe', 'daily')
        
        # Check cache
        cache_key = create_cache_key({'symbol': symbol, 'timeframe': timeframe})
        cached_analysis = cache.get(cache_key)
        
        if cached_analysis:
            return Response({
                'success': True,
                'data': cached_analysis,
                'cached': True,
                'timestamp': timezone.now()
            })
        
        start_time = timezone.now()
        
        # Use AI agent with AFX Kwayisi website scraping
        logger.info(f"Running AI analysis for {symbol} using FT website scraping")
        analysis_data = market_agent.analyze_stock(symbol, timeframe)
        
        # Check if analysis was successful
        if 'error' in analysis_data and analysis_data['error']:
            return Response({
                'success': False,
                'error': analysis_data['error'],
                'timestamp': timezone.now()
            }, status=status.HTTP_404_NOT_FOUND)
        
        response_time = (timezone.now() - start_time).total_seconds()
        
        # Log the request
        log_ai_request(
            request_type='stock_analysis',
            input_data={'symbol': symbol, 'timeframe': timeframe},
            output_data=analysis_data,
            symbol=symbol,
            success=True,
            response_time=response_time
        )
        
        # Save analysis to database
        try:
            stock, created = Stock.objects.get_or_create(
                symbol=symbol,
                defaults={'name': analysis_data.get('company_name', f'{symbol} Company')}
            )
            
            # Update stock name if it exists
            if not created and analysis_data.get('company_name'):
                stock.name = analysis_data['company_name']
                stock.save()
            
            # Create stock analysis record
            stock_analysis = StockAnalysis.objects.create(
                stock=stock,
                analysis_type='AI_ANALYSIS',
                analysis_data=analysis_data,
                timeframe=timeframe,
                is_active=True
            )
            
            analysis_data['analysis_id'] = stock_analysis.id
            
        except Exception as db_error:
            logger.warning(f"Failed to save analysis to database: {db_error}")
            # Continue even if database save fails
        
        # Cache for 5 minutes (300 seconds) - shorter for live data
        cache.set(cache_key, analysis_data, 300)
        
        return Response({
            'success': True,
            'data': analysis_data,
            'response_time': response_time,
            'timestamp': timezone.now()
        })
        
    except Exception as e:
        logger.error(f"Stock analysis error for {request.data.get('symbol')}: {e}")
        return Response({
            'success': False,
            'error': f'Analysis failed: {str(e)}',
            'timestamp': timezone.now()
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def stock_analysis_history(request):
    """Get historical analyses for a stock"""
    symbol = request.GET.get('symbol')
    
    if not symbol:
        return Response({
            'success': False,
            'error': 'Symbol parameter is required'
        }, status=400)
    
    stock = get_object_or_404(Stock, symbol=symbol.upper())
    analyses = StockAnalysis.objects.filter(stock=stock, is_active=True).order_by('-analysis_date')[:10]
    
    serializer = StockAnalysisSerializer(analyses, many=True)
    return Response({
        'success': True,
        'stock': stock.symbol,
        'stock_name': stock.name,
        'analyses': serializer.data,
        'count': analyses.count(),
        'timestamp': timezone.now()
    })

@api_view(['GET'])
def get_stock_detail(request, symbol):
    """Get detailed information for a specific stock"""
    try:
        symbol = symbol.upper()
        
        # Get current analysis
        analysis_data = market_agent.analyze_stock(symbol)
        
        if 'error' in analysis_data and analysis_data['error']:
            return Response({
                'success': False,
                'error': analysis_data['error'],
                'timestamp': timezone.now()
            }, status=status.HTTP_404_NOT_FOUND)
        
        # Get historical analyses
        stock = get_object_or_404(Stock, symbol=symbol)
        historical_analyses = StockAnalysis.objects.filter(
            stock=stock, 
            is_active=True
        ).order_by('-analysis_date')[:5]
        
        historical_serializer = StockAnalysisSerializer(historical_analyses, many=True)
        
        return Response({
            'success': True,
            'current_analysis': analysis_data,
            'historical_analyses': historical_serializer.data,
            'stock_info': {
                'symbol': stock.symbol,
                'name': stock.name,
                'exchange': 'NSE Kenya'
            },
            'timestamp': timezone.now()
        })
        
    except Exception as e:
        logger.error(f"Stock detail error for {symbol}: {e}")
        return Response({
            'success': False,
            'error': f'Failed to fetch stock details: {str(e)}',
            'timestamp': timezone.now()
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def bulk_analyze_stocks(request):
    """Analyze multiple stocks at once"""
    try:
        symbols = request.data.get('symbols', [])
        
        if not symbols:
            return Response({
                'success': False,
                'error': 'Symbols list is required'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        if len(symbols) > 20:
            return Response({
                'success': False,
                'error': 'Maximum 20 symbols allowed per request'
            }, status=status.HTTP_400_BAD_REQUEST)
        
        results = []
        failed_symbols = []
        
        for symbol in symbols:
            try:
                symbol = symbol.upper()
                analysis = market_agent.analyze_stock(symbol)
                
                if 'error' in analysis and analysis['error']:
                    failed_symbols.append({
                        'symbol': symbol,
                        'error': analysis['error']
                    })
                else:
                    results.append(analysis)
            except Exception as e:
                failed_symbols.append({
                    'symbol': symbol,
                    'error': str(e)
                })
                continue
        
        return Response({
            'success': True,
            'analyzed_count': len(results),
            'failed_count': len(failed_symbols),
            'results': results,
            'failed_symbols': failed_symbols,
            'timestamp': timezone.now()
        })
        
    except Exception as e:
        logger.error(f"Bulk analysis error: {e}")
        return Response({
            'success': False,
            'error': f'Bulk analysis failed: {str(e)}',
            'timestamp': timezone.now()
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def market_summary(request):
    """Get market summary and top movers"""
    try:
        # Get all stocks data
        all_stocks_data = market_agent.get_all_stocks()
        
        if not all_stocks_data.get('success'):
            # Fallback to analyzing major stocks
            major_stocks = ['SCOM', 'EQTY', 'KCB', 'COOP', 'EABL', 'ABSA', 'NCBA']
            stocks_data = []
            
            for symbol in major_stocks:
                try:
                    analysis = market_agent.analyze_stock(symbol)
                    if 'error' not in analysis or not analysis['error']:
                        stocks_data.append(analysis)
                except Exception as e:
                    logger.warning(f"Failed to analyze {symbol}: {e}")
                    continue
            
            all_stocks_data = {'data': stocks_data}
        
        stocks = all_stocks_data.get('data', [])
        
        # Calculate market summary
        gainers = sorted([s for s in stocks if s.get('percent_change', 0) > 0], 
                        key=lambda x: x.get('percent_change', 0), reverse=True)[:5]
        
        losers = sorted([s for s in stocks if s.get('percent_change', 0) < 0], 
                       key=lambda x: x.get('percent_change', 0))[:5]
        
        most_active = sorted(stocks, 
                           key=lambda x: x.get('volume', 0), reverse=True)[:5]
        
        return Response({
            'success': True,
            'market_summary': {
                'total_stocks': len(stocks),
                'gainers_count': len([s for s in stocks if s.get('percent_change', 0) > 0]),
                'losers_count': len([s for s in stocks if s.get('percent_change', 0) < 0]),
                'unchanged_count': len([s for s in stocks if s.get('percent_change', 0) == 0]),
            },
            'top_gainers': gainers,
            'top_losers': losers,
            'most_active': most_active,
            'timestamp': timezone.now()
        })
        
    except Exception as e:
        logger.error(f"Market summary error: {e}")
        return Response({
            'success': False,
            'error': f'Failed to generate market summary: {str(e)}',
            'timestamp': timezone.now()
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
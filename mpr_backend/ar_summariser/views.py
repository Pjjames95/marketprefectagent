from django.conf import settings

from django.shortcuts import get_object_or_404
from rest_framework.decorators import api_view, parser_classes
from rest_framework.parsers import MultiPartParser, FormParser, JSONParser
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
import hashlib
import io
import logging
from PyPDF2 import PdfReader
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.utils import timezone
from django.core.cache import cache
from stocks_analyser.models import Stock
from agent.core import market_agent 
from agent.views import create_cache_key, log_ai_request
from .models import CompanyReport, ReportSummary
from .serializers import (
    CompanyReportSerializer, ReportSummarySerializer,
    ReportSummaryRequestSerializer
)

logger = logging.getLogger(__name__)




logger = logging.getLogger(__name__)

@api_view(['POST'])
@csrf_exempt
@parser_classes([MultiPartParser, FormParser, JSONParser]) 
def summarize_report(request):
    logger.info("SUMMARIZE REQUEST RECEIVED")
    logger.info(f"Content-Type: {request.content_type}")
    logger.info(f"FILES: {list(request.FILES.keys())}")
    logger.info(f"DATA: {request.data}")

    report_text = None

    # 1. File upload (PDF/TXT)
    if request.FILES:
        file = request.FILES.get('report_file') or request.FILES.get('file')
        if file:
            try:
                content = file.read()
                if file.name.lower().endswith('.pdf'):
                    from PyPDF2 import PdfReader
                    import io
                    reader = PdfReader(io.BytesIO(content))
                    report_text = "\n".join(page.extract_text() or "" for page in reader.pages)
                else:
                    report_text = content.decode('utf-8', errors='ignore')
            except Exception as e:
                logger.error(f"File error: {e}")
                return Response({"success": False, "error": "Invalid file"}, status=400)

    # 2. Text paste (JSON)
    if not report_text:
        report_text = request.data.get('report_text', '').strip()

    if not report_text or len(report_text) < 100:
        return Response({
            "success": False,
            "error": "No valid content found"
        }, status=400)

    company = request.data.get('company') or request.data.get('symbol') or "Uploaded Report"

    try:
        result = market_agent.summarize_report(
            company=company,
            report_text=report_text
        )

        return Response({
            "success": True,
            "data": result
        })
    except Exception as e:
        logger.exception("AI failed")
        return Response({
            "success": False,
            "error": "AI error"
        }, status=500)

@api_view(['GET'])
def company_reports(request, symbol):
    """Get all reports for a company"""
    stock = get_object_or_404(Stock, symbol=symbol.upper())
    reports = CompanyReport.objects.filter(company=stock).order_by('-report_date')
    
    serializer = CompanyReportSerializer(reports, many=True)
    return Response({
        'success': True,
        'company': stock.symbol,
        'reports': serializer.data,
        'count': reports.count()
    })

@api_view(['GET'])
def report_summary_detail(request, summary_id):
    """Get specific report summary"""
    report_summary = get_object_or_404(ReportSummary, id=summary_id)
    serializer = ReportSummarySerializer(report_summary)
    
    return Response({
        'success': True,
        'data': serializer.data
    })

@api_view(['GET'])
def latest_company_summary(request, symbol):
    """Get latest summary for a company"""
    stock = get_object_or_404(Stock, symbol=symbol.upper())
    
    # Get latest report summary
    latest_summary = ReportSummary.objects.filter(
        company_report__company=stock,
        is_current=True
    ).order_by('-created_at').first()
    
    if not latest_summary:
        return Response({
            'success': False,
            'error': 'No summary available for this company',
            'timestamp': timezone.now()
        }, status=status.HTTP_404_NOT_FOUND)
    
    serializer = ReportSummarySerializer(latest_summary)
    return Response({
        'success': True,
        'data': serializer.data
    })
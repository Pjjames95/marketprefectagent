from rest_framework import serializers
from .models import CompanyReport, ReportSummary

class CompanyReportSerializer(serializers.ModelSerializer):
    company_symbol = serializers.CharField(source='company.symbol', read_only=True)
    company_name = serializers.CharField(source='company.name', read_only=True)

    class Meta:
        model = CompanyReport
        fields = [
            'id', 'company_symbol', 'company_name', 'report_type', 'fiscal_year',
            'report_date', 'report_url', 'pdf_file', 'extracted_text',
            'is_processed', 'processed_at', 'created_at'
        ]
        read_only_fields = ['created_at', 'processed_at']

class ReportSummarySerializer(serializers.ModelSerializer):
    company_symbol = serializers.CharField(source='company_report.company.symbol', read_only=True)
    company_name = serializers.CharField(source='company_report.company.name', read_only=True)
    fiscal_year = serializers.CharField(source='company_report.fiscal_year', read_only=True)

    class Meta:
        model = ReportSummary
        fields = [
            'id', 'company_symbol', 'company_name', 'fiscal_year',
            'executive_summary', 'investment_rating', 'financial_metrics',
            'growth_metrics', 'valuation_metrics', 'risk_factors', 'risk_level',
            'growth_catalysts', 'competitive_analysis', 'industry_outlook',
            'ai_analysis', 'confidence_score', 'ai_model_used', 'is_current',
            'created_at'
        ]
        read_only_fields = ['created_at']

class ReportSummaryRequestSerializer(serializers.Serializer):
    company = serializers.CharField(max_length=100, required=True)
    report_text = serializers.CharField(required=False, allow_blank=True)
    report_url = serializers.URLField(required=False, allow_blank=True)
    fiscal_year = serializers.CharField(required=False, default='2023')

    def validate(self, data):
        """Ensure at least one of report_text or report_url is provided"""
        if not data.get('report_text') and not data.get('report_url'):
            raise serializers.ValidationError(
                "Either report_text or report_url must be provided"
            )
        return data
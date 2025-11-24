from rest_framework import serializers
from .models import Stock, StockData, StockAnalysis, TechnicalIndicator, FinancialTimesRawData

class StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Stock
        fields = ['id', 'symbol', 'name', 'sector', 'industry', 'is_active']

class StockDataSerializer(serializers.ModelSerializer):
    symbol = serializers.CharField(source='stock.symbol', read_only=True)
    price_change = serializers.SerializerMethodField()
    percent_change = serializers.SerializerMethodField()

    class Meta:
        model = StockData
        fields = [
            'id', 'symbol', 'date', 'open_price', 'high_price', 'low_price',
            'close_price', 'volume', 'adjusted_close', 'price_change', 'percent_change'
        ]

    def get_price_change(self, obj):
        if obj.open_price and obj.close_price:
            return float(obj.close_price - obj.open_price)
        return 0.0

    def get_percent_change(self, obj):
        if obj.open_price and obj.close_price and obj.open_price != 0:
            return float(((obj.close_price - obj.open_price) / obj.open_price) * 100)
        return 0.0

class TechnicalIndicatorSerializer(serializers.ModelSerializer):
    symbol = serializers.CharField(source='stock.symbol', read_only=True)

    class Meta:
        model = TechnicalIndicator
        fields = ['id', 'symbol', 'date', 'indicator_type', 'value', 'signal']

class StockAnalysisSerializer(serializers.ModelSerializer):
    symbol = serializers.CharField(source='stock.symbol', read_only=True)
    stock_name = serializers.CharField(source='stock.name', read_only=True)

    class Meta:
        model = StockAnalysis
        fields = [
            'id', 'symbol', 'stock_name', 'analysis_date', 'timeframe',
            'technical_analysis', 'sentiment', 'risk_level', 'recommendation',
            'confidence_score', 'support_level', 'resistance_level',
            'price_target', 'stop_loss', 'ai_model_used', 'is_active', 'analysis_type', 'analysis_data',
        ]
        read_only_fields = ['analysis_date']

class StockAnalysisRequestSerializer(serializers.Serializer):
    symbol = serializers.CharField(max_length=10, required=True)
    timeframe = serializers.ChoiceField(
        choices=[('daily', 'Daily'), ('weekly', 'Weekly'), ('monthly', 'Monthly')],
        default='daily',
        required=False
    )

    def validate_symbol(self, value):
        return value.upper().strip()
    

class FinancialTimesRawDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = FinancialTimesRawData
        fields = ['id', 'stock', 'date', 'open_price', 'high_price', 'low_price', 'previous_close', 'volume', 'price_kes', 'todays_change', 'todays_change_pct', 'shares_traded', 'average_volume', 'one_year_change_pct', 'beta',
        'bid_price', 'offer_price', 'shares_outstanding', 'free_float', 'pe_ratio', 'market_cap',
          'eps', 'annual_dividend', 'annual_dividend_yield', 'scraped_at', 'data_quality_score', 'is_processed']
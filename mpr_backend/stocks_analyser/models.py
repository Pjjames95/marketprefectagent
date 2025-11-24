from django.db import models

# Create your models here.
from django.utils import timezone

class Stock(models.Model):
    """NSE listed companies"""
    symbol = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=200)
    sector = models.CharField(max_length=100, blank=True, null=True)
    industry = models.CharField(max_length=100, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['symbol']
    
    def __str__(self):
        return f"{self.symbol} - {self.name}"

class StockData(models.Model):
    """Historical and real-time stock data"""
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='price_data')
    date = models.DateField()
    open_price = models.DecimalField(max_digits=10, decimal_places=2)
    high_price = models.DecimalField(max_digits=10, decimal_places=2)
    low_price = models.DecimalField(max_digits=10, decimal_places=2)
    close_price = models.DecimalField(max_digits=10, decimal_places=2)
    volume = models.BigIntegerField()
    adjusted_close = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    class Meta:
        unique_together = ['stock', 'date']
        ordering = ['-date']
        indexes = [
            models.Index(fields=['stock', 'date']),
        ]
    
    def __str__(self):
        return f"{self.stock.symbol} - {self.date} - KES {self.close_price}"

class TechnicalIndicator(models.Model):
    """Calculated technical indicators"""
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='indicators')
    date = models.DateField()
    indicator_type = models.CharField(max_length=50)  # RSI(Relative Strength Index), MACD(Moving Average Convergence/Divergence), etc.
    value = models.DecimalField(max_digits=10, decimal_places=4)
    signal = models.CharField(max_length=20, blank=True, null=True)  # Buy, Sell, Hold
    
    class Meta:
        unique_together = ['stock', 'date', 'indicator_type']
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.stock.symbol} - {self.indicator_type} - {self.date}"

class StockAnalysis(models.Model):
    """Store AI-generated stock analyses"""
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='analyses')
    analysis_date = models.DateTimeField(default=timezone.now)
    timeframe = models.CharField(max_length=10, default='daily')
    
    # AI Analysis Results
    technical_analysis = models.TextField()
    sentiment = models.CharField(max_length=50)
    risk_level = models.CharField(max_length=20)  # Low, Medium, High
    recommendation = models.CharField(max_length=20)  # STRONG_BUY, BUY, HOLD, SELL, STRONG_SELL
    confidence_score = models.IntegerField(default=65)
    
    # Key Levels
    support_level = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    resistance_level = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    
    # Additional Metrics
    price_target = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    stop_loss = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Metadata
    ai_model_used = models.CharField(max_length=50, default='gemini-2.5-flash')
    analysis_type=models.CharField(max_length=20, default='automated')  # automated, manual
    analysis_data = models.JSONField(blank=True, null=True)  # Raw data from AI analysis
    is_active = models.BooleanField(default=True)
    
    class Meta:
        ordering = ['-analysis_date']
        indexes = [
            models.Index(fields=['stock', 'analysis_date']),
            models.Index(fields=['recommendation', 'analysis_date']),
        ]
    
    def __str__(self):
        return f"{self.stock.symbol} Analysis - {self.analysis_date.date()}"
    

class NSEStock(models.Model):
    SECTOR_CHOICES = [
        ('banking', 'Banking'),
        ('telecom', 'Telecommunications'),
        ('manufacturing', 'Manufacturing'),
        ('agriculture', 'Agriculture'),
        ('insurance', 'Insurance'),
        ('investment', 'Investment'),
        ('energy', 'Energy'),
        ('commercial', 'Commercial & Services'),
        ('automobile', 'Automobile & Accessories'),
        ('construction', 'Construction & Allied'),
        ('growth', 'Growth Enterprise Market Segment'),
    ]

    symbol = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=200)
    sector = models.CharField(max_length=50, choices=SECTOR_CHOICES)
    is_active = models.BooleanField(default=True)
    market_cap = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    listed_date = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'NSE Stock'
        verbose_name_plural = 'NSE Stocks'
        ordering = ['symbol']

    def __str__(self):
        return f"{self.symbol} - {self.name}"


class FinancialTimesRawData(models.Model):
    """Store all raw Financial Times data for comprehensive analysis"""
    stock = models.ForeignKey(Stock, on_delete=models.CASCADE, related_name='ft_raw_data')
    date = models.DateField()
    
    # Core price data (maps to StockData)
    price_kes = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    todays_change = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    todays_change_pct = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    open_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    high_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    low_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    previous_close = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Volume and trading data
    shares_traded = models.BigIntegerField(null=True, blank=True)  # Maps to volume
    average_volume = models.BigIntegerField(null=True, blank=True)
    
    # Technical indicators from FT
    one_year_change_pct = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    beta = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Market structure
    bid_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    offer_price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    shares_outstanding = models.BigIntegerField(null=True, blank=True)
    free_float = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Valuation metrics
    pe_ratio = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    market_cap = models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    eps = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Dividend data
    annual_dividend = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    annual_dividend_yield = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    
    # Metadata
    scraped_at = models.DateTimeField(auto_now_add=True)
    data_quality_score = models.IntegerField(default=100)  # 0-100 score of data completeness
    is_processed = models.BooleanField(default=False)
    
    class Meta:
        unique_together = ['stock', 'date']
        ordering = ['-date']
        indexes = [
            models.Index(fields=['stock', 'date']),
            models.Index(fields=['is_processed']),
        ]
    
    def __str__(self):
        return f"FT Raw Data - {self.stock.symbol} - {self.date}"
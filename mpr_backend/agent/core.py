import io
from venv import logger
import PyPDF2
import requests
from bs4 import BeautifulSoup
import re
from typing import Dict, Any, List
from datetime import datetime, timezone
import random
from dotenv import load_dotenv
import json
import logging
import vertexai
import google.generativeai as genai
from google.cloud import aiplatform
from vertexai.generative_models import GenerativeModel, GenerationConfig, HarmCategory, HarmBlockThreshold
from google.auth import default
from .models import ( AIRequestLog, CachedAnalysis)
import os

from stocks_analyser.models import FinancialTimesRawData, Stock, StockData, StockAnalysis, TechnicalIndicator

logger = logging.getLogger(__name__)

class MarketPrefectAgent:
    """Enhanced MarketPrefectAgent with comprehensive FT data + AI analysis"""
    
    def __init__(self):
        print("Enhanced MarketPrefectAgent initialized with comprehensive FT data + AI analysis")
        self.base_url = "https://markets.ft.com/data/equities/tearsheet/summary"
        self.ai_available = False
        self.model = None
        self._init_vertex_ai()
        
    def _init_vertex_ai(self):
        """Initialize Vertex AI with Gemini (enterprise-grade)"""
        try:
            credentials, project_id = default()
            
            PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT_ID") or project_id
            LOCATION = os.getenv("GOOGLE_CLOUD_LOCATION", "us-central1")

            if not PROJECT_ID:
                raise ValueError("GOOGLE_CLOUD_PROJECT_ID not set and not detected")

            vertexai.init(project=PROJECT_ID, location=LOCATION)
            self.model = GenerativeModel("gemini-2.5-flash")

            self.generation_config = GenerationConfig(
                temperature=0.3,

            )

            self.safety_settings = {
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
            }

            # Test connection
            response = self.model.generate_content(
                "Say 'Vertex AI ready'",
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            print(f"Vertex AI + Gemini connected: {response.text}")
            self.ai_available = True

        except Exception as e:
            print(f"Vertex AI init failed: {e}")
            self.ai_available = False

    def analyze_stock(self, symbol: str, timeframe: str = "daily") -> Dict[str, Any]:
        """Comprehensive stock analysis with enhanced FT data + AI intelligence"""
        try:
            symbol = symbol.upper()
            
            # Step 1: Get comprehensive real-time data
            scraped_data = self.scrape_comprehensive_ft_data(symbol)
            
            if scraped_data and scraped_data.get('price_kes', 0) > 0:
                current_price = scraped_data['price_kes']
                change = scraped_data.get('todays_change', 0)
                change_percent = scraped_data.get('todays_change_pct', 0)
                volume = scraped_data.get('volume', 0)
                company_name = scraped_data.get('company_name', f"{symbol} Company")
                data_source = "Financial Times Comprehensive"
                
                print(f"📊 Comprehensive FT data for {symbol}: Price={current_price}, Change={change}, Change%={change_percent}, Volume={volume}")
                additional_ft_data = self._extract_additional_ft_data(scraped_data)
            else:
                # Fallback to realistic data generation
                print(f"FT scraping limited for {symbol}, using enhanced data generation")
                current_price, change_percent, volume = self._generate_enhanced_realistic_data(symbol)
                change = current_price * (change_percent / 100)
                company_name = self._get_company_name(symbol)
                data_source = "Enhanced Data Generation"
                additional_ft_data = {}
            
            # Step 2: Calculate technical indicators and generate analysis
            technicals = self._calculate_technicals(current_price, change_percent)
            analysis = self._generate_analysis_with_ai(
                symbol, current_price, change_percent, technicals, company_name, additional_ft_data
            )
            
            # Step 3: Combine all data
            result = self._build_result_dict(
                symbol, company_name, current_price, change, change_percent, 
                volume, data_source, scraped_data, analysis
            )
            
            # Step 4: Calculate support & resistance levels
            self._calculate_support_resistance(result, analysis)
            
            print(f"🎯 AI-ENHANCED ANALYSIS → Confidence: {result['confidence_score']} | "
                  f"Support: {result['support_level']} | Resistance: {result['resistance_level']}")

            return result
            
        except Exception as e:
            print(f"Analysis error for {symbol}: {e}")
            return self._get_error_response(symbol, str(e))

    def _extract_additional_ft_data(self, scraped_data: Dict) -> Dict[str, Any]:
        """Extract additional FT metrics for AI analysis"""
        metrics = ['beta', 'pe_ratio', 'market_cap', 'eps', 'annual_dividend_yield', 
                  'one_year_change_pct', 'shares_outstanding', 'free_float', 'bid_price', 'offer_price']
        
        additional_data = {}
        for metric in metrics:
            if metric in scraped_data:
                additional_data[metric] = scraped_data[metric]
        
        if additional_data:
            print(f"📈 Additional FT metrics: {additional_data}")
        
        return additional_data

    def _build_result_dict(self, symbol: str, company_name: str, current_price: float, 
                          change: float, change_percent: float, volume: int, 
                          data_source: str, scraped_data: Dict, analysis: Dict) -> Dict[str, Any]:
        """Build the comprehensive result dictionary"""
        previous_close = scraped_data.get('previous_close', current_price - change) if scraped_data else current_price - change
        
        result = {
            'symbol': symbol,
            'company_name': company_name,
            'current_price': round(current_price, 2),
            'change': round(change, 2),
            'percent_change': round(change_percent, 2),
            'previous_close': round(previous_close, 2),
            'open_price': scraped_data.get('open_price', round(current_price * 0.995, 2)) if scraped_data else round(current_price * 0.995, 2),
            'day_high': scraped_data.get('high_price', round(current_price * 1.015, 2)) if scraped_data else round(current_price * 1.015, 2),
            'day_low': scraped_data.get('low_price', round(current_price * 0.985, 2)) if scraped_data else round(current_price * 0.985, 2),
            'volume': volume,
            'timestamp': datetime.now().isoformat(),
            'exchange': 'NSE Kenya',
            'currency': 'KES',
            'data_source': data_source,
            'ai_enhanced': analysis.get('ai_enhanced', False),
            **analysis
        }

        # Include additional FT data
        ft_metrics = analysis.get('ft_additional_metrics', {})
        if ft_metrics:
            result['ft_additional_metrics'] = {k: v for k, v in ft_metrics.items() if v is not None}

        # Ensure confidence score is valid
        confidence = result.get('confidence_score', 65)
        if not isinstance(confidence, (int, float)) or confidence < 0 or confidence > 100:
            confidence = 65
        result['confidence_score'] = int(confidence)

        return result

    def _calculate_support_resistance(self, result: Dict, analysis: Dict):
        """Calculate support and resistance levels"""
        price = result['current_price'] if result['current_price'] > 0 else 50.0

        # Default levels (±3%)
        support = round(price * 0.97, 2)
        resistance = round(price * 1.03, 2)

        # Use AI-provided key_levels if valid
        key_levels = analysis.get('key_levels', {})
        if isinstance(key_levels, dict):
            if key_levels.get('support') and key_levels['support'] > 0:
                support = round(float(key_levels['support']), 2)
            if key_levels.get('resistance') and key_levels['resistance'] > 0:
                resistance = round(float(key_levels['resistance']), 2)

        result['support_level'] = support
        result['resistance_level'] = resistance

    def _generate_analysis_with_ai(self, symbol: str, price: float, change_percent: float, 
                                 technicals: Dict, company_name: str, additional_ft_data: Dict = None) -> Dict[str, Any]:
        """Generate trading analysis enhanced with Vertex AI and Gemini AI"""
        try:
            if self.ai_available and self.model:
                ai_analysis = self._generate_ai_analysis(symbol, price, change_percent, technicals, company_name, additional_ft_data)
                if ai_analysis and 'confidence_score' in ai_analysis:
                    return {
                        **ai_analysis,
                        'ai_enhanced': True,
                        'analysis_source': 'Google Vertex AI and Gemini AI'
                    }
                elif ai_analysis:
                    print(f"⚠️ AI analysis missing confidence_score, adding default: 65")
                    ai_analysis['confidence_score'] = 65
                    return {
                        **ai_analysis,
                        'ai_enhanced': True,
                        'analysis_source': 'Google Vertex AI and Gemini AI'
                    }
        except Exception as e:
            print(f"⚠️ AI analysis failed, falling back to rule-based: {e}")
        
        # Fallback to rule-based analysis
        rule_based = self._generate_rule_based_analysis(symbol, price, change_percent, technicals)
        return {
            **rule_based,
            'ai_enhanced': False,
            'analysis_source': 'Rule-based'
        }

    def _generate_ai_analysis(self, symbol: str, price: float, change_percent: float, 
                            technicals: Dict, company_name: str, additional_ft_data: Dict = None) -> Dict[str, Any]:
        """Generate AI-powered analysis using comprehensive data"""
        try:
            prompt = self._build_ai_prompt(symbol, company_name, price, change_percent, technicals, additional_ft_data)
            
            response = self.model.generate_content(
                prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            
            return self._parse_ai_response(response.text, symbol, price, change_percent, additional_ft_data)
            
        except Exception as e:
            print(f"❌ AI analysis failed: {e}")
            return None
        

    def _build_ai_prompt(self, symbol: str, company_name: str, price: float, 
                        change_percent: float, technicals: Dict, additional_ft_data: Dict) -> str:
        """Build comprehensive AI prompt"""
        return f"""
        As a senior financial analyst specializing in the Nairobi Securities Exchange, provide a comprehensive analysis of {company_name} ({symbol}) stock.
        
        CURRENT MARKET DATA:
        - Current Price: KES {price:.2f}
        - Daily Change: {change_percent:+.2f}%
        - Technical Momentum: {technicals['price_momentum']}
        - Volatility: {technicals['volatility']}
        - Market Phase: {technicals['market_phase']}
        
        ADDITIONAL FUNDAMENTAL METRICS:
        {self._format_additional_data(additional_ft_data)}

        EPS PARSING RULES (Apply these rules internally to the Raw EPS Data before analysis):
        1. If EPS contains null indicators ('-', 'N/A', '—', 'n/a'), treat as unavailable
        2. Extract numeric values from formats like "KES 35.25", "$35.25", "35.25 EPS", "35.25 per share"
        3. Remove comma separators (e.g., "1,234.56" becomes 1234.56)
        4. SANITY CHECK (do not mention in response): For NSE stocks, EPS should typically be between 1-50 KES
        - If extracted value > 1000 and < 10000: Divide by 1000 (multiplier error from scraping)
        - If extracted value >= 10000: Divide by 1000 (multiplier error from scraping)
        
        ANALYSIS REQUIREMENTS:
        1. Trading Recommendation (STRONG_BUY, BUY, HOLD, SELL, STRONG_SELL)
        2. Confidence Score (0-100) - THIS IS REQUIRED AND MUST BE INCLUDED
        3. Comprehensive technical analysis considering all available metrics
        4. Short-term outlook (1-4 weeks)
        5. Risk assessment with specific risk factors
        6. Key support and resistance levels
        7. Market sentiment analysis
        8. Position sizing suggestion if applicable
        
        CONTEXT: NSE Kenya market, considering local economic factors, sector performance, and market liquidity.
        
        Provide a professional, actionable analysis that institutional traders would find valuable.
        Focus on data-driven insights and specific price levels.

        IMPORTANT: Use plain text only, no markdown, asterisks, or except bold text to indicate a field or title.
        Write in complete sentences with proper capitalization.
        """

    def _format_additional_data(self, additional_ft_data: Dict) -> str:
        """Format additional FT data for AI prompt"""
        if not additional_ft_data:
            return "No additional fundamental data available."
        
        formatted = []
        metrics_mapping = {
            'beta': 'Beta',
            'pe_ratio': 'P/E Ratio',
            'market_cap': 'Market Cap',
            'eps': 'EPS',
            'annual_dividend_yield': 'Dividend Yield',
            'one_year_change_pct': '1-Year Change',
            'shares_outstanding': 'Shares Outstanding',
            'free_float': 'Free Float',
            'bid_price': 'Bid Price',
            'offer_price': 'Offer Price'
        }
        
        for key, value in additional_ft_data.items():
            if value is not None and key in metrics_mapping:
                display_name = metrics_mapping[key]
                if key == 'market_cap':
                    formatted.append(f"- {display_name}: KES {value:,.0f}")
                elif key in ['annual_dividend_yield', 'one_year_change_pct']:
                    formatted.append(f"- {display_name}: {value:.2f}%")
                else:
                    formatted.append(f"- {display_name}: {value}")
        
        return "\n".join(formatted) if formatted else "Limited additional data available."

    def _parse_ai_response(self, ai_text: str, symbol: str, price: float, change_percent: float, additional_ft_data: Dict = None) -> Dict[str, Any]:
        """Enhanced AI response parsing with comprehensive data"""
        try:
            # Extract recommendation
            recommendation_match = re.search(r'(STRONG_BUY|BUY|HOLD|SELL|STRONG_SELL)', ai_text, re.IGNORECASE)
            recommendation = recommendation_match.group(1).upper() if recommendation_match else "HOLD"
            
            # Extract confidence score
            confidence = self._extract_confidence_score(ai_text)
            
            # Determine sentiment and risk
            sentiment, risk_level = self._derive_sentiment_risk(recommendation, change_percent, additional_ft_data)
            
            # Calculate intelligent levels
            support, resistance = self._calculate_intelligent_levels(price, change_percent, additional_ft_data)
            price_target = self._calculate_price_target(price, recommendation, change_percent, additional_ft_data)
            stop_loss = self._calculate_stop_loss(price, support, risk_level)

            return {
                "technical_analysis": ai_text.strip(),
                "sentiment": sentiment,
                "risk_level": risk_level,
                "recommendation": recommendation,
                "confidence_score": min(confidence, 100),
                "key_levels": {
                    "support": round(support, 2),
                    "resistance": round(resistance, 2)
                },
                "price_target": round(price_target, 2) if price_target else None,
                "stop_loss": round(stop_loss, 2) if stop_loss else None
            }
            
        except Exception as e:
            print(f"❌ AI response parsing failed: {e}")
            return None
    
    def _clean_ai_text(self, ai_text: str) -> str:
        """Clean AI text by removing markdown formatting and asterisks"""
        if not ai_text:
            return ""
        
        # Remove asterisks used for emphasis
        cleaned = re.sub(r'\*{1,3}', '', ai_text)
        
        # Remove markdown headers (###, ##, #)
        cleaned = re.sub(r'^#+\s*', '', cleaned, flags=re.MULTILINE)
        
        # Remove markdown list indicators (-, *, •)
        cleaned = re.sub(r'^[\s]*[-*•]\s*', '', cleaned, flags=re.MULTILINE)
        
        # Remove extra whitespace
        cleaned = re.sub(r'\n\s*\n', '\n\n', cleaned)  # Multiple newlines to double
        cleaned = re.sub(r'[ \t]+', ' ', cleaned)  # Multiple spaces to single
        
        # Remove leading/trailing whitespace
        cleaned = cleaned.strip()
        
        return cleaned

    def _extract_confidence_score(self, ai_text: str) -> int:
        """Extract confidence score from AI response"""
        confidence_patterns = [
            r'confidence[^\d]*(\d{1,3})',
            r'confidence score[^\d]*(\d{1,3})',
            r'confidence:\s*(\d{1,3})',
            r'(\d{1,3})%\s*confidence',
        ]
        
        for pattern in confidence_patterns:
            confidence_match = re.search(pattern, ai_text, re.IGNORECASE)
            if confidence_match:
                try:
                    return int(confidence_match.group(1))
                except ValueError:
                    continue
        return 65  # Default

    def _derive_sentiment_risk(self, recommendation: str, change_percent: float, additional_ft_data: Dict) -> tuple:
        """Derive sentiment and risk based on comprehensive data"""
        sentiment_map = {
            'STRONG_BUY': 'Very Bullish',
            'BUY': 'Bullish',
            'HOLD': 'Neutral',
            'SELL': 'Bearish',
            'STRONG_SELL': 'Very Bearish'
        }
        sentiment = sentiment_map.get(recommendation, 'Neutral')
        
        # Enhanced risk assessment
        risk_level = 'Medium'
        beta = additional_ft_data.get('beta') if additional_ft_data else None
        
        if beta:
            if beta > 1.3:
                risk_level = 'High'
            elif beta < 0.7:
                risk_level = 'Low'
        
        # Adjust risk based on price movement
        if abs(change_percent) > 5:
            risk_level = 'High'
        elif abs(change_percent) > 2:
            risk_level = 'Medium-High'
        
        return sentiment, risk_level

    def _calculate_intelligent_levels(self, price: float, change_percent: float, additional_ft_data: Dict) -> tuple:
        """Calculate intelligent support/resistance levels using multiple factors"""
        base_support = price * 0.97
        base_resistance = price * 1.03
        
        # Adjust based on volatility (beta)
        beta = additional_ft_data.get('beta') if additional_ft_data else 1.0
        volatility_factor = 1 + (beta - 1.0) * 0.1
        
        # Adjust based on recent performance
        performance_factor = 1 + abs(change_percent) / 100
        
        support = base_support * (1 - (volatility_factor - 1)) * (1 - (performance_factor - 1))
        resistance = base_resistance * volatility_factor * performance_factor
        
        return support, resistance

    def _calculate_price_target(self, price: float, recommendation: str, change_percent: float, additional_ft_data: Dict) -> float:
        """Calculate intelligent price target"""
        pe_ratio = additional_ft_data.get('pe_ratio') if additional_ft_data else None
        
        base_target = price
        
        # Adjust based on recommendation
        recommendation_factors = {
            'STRONG_BUY': 1.15,
            'BUY': 1.08,
            'SELL': 0.92,
            'STRONG_SELL': 0.85
        }
        base_target *= recommendation_factors.get(recommendation, 1.0)
        
        # Adjust based on P/E ratio if available
        if pe_ratio:
            if pe_ratio < 12:  # Potentially undervalued
                base_target *= 1.05
            elif pe_ratio > 25:  # Potentially overvalued
                base_target *= 0.95
        
        return base_target

    def _calculate_stop_loss(self, price: float, support: float, risk_level: str) -> float:
        """Calculate stop loss based on support and risk"""
        risk_factors = {
            'High': 0.92,
            'Medium-High': 0.94,
            'Medium': 0.95,
            'Low': 0.97
        }
        
        risk_factor = risk_factors.get(risk_level, 0.95)
        stop_loss_based_on_risk = price * risk_factor
        
        # Use the more conservative of the two
        return min(stop_loss_based_on_risk, support * 0.98)

    def _generate_rule_based_analysis(self, symbol: str, price: float, change_percent: float, technicals: Dict) -> Dict[str, Any]:
        """Enhanced rule-based analysis fallback"""
        if change_percent > 3 and technicals['price_momentum'] == "Strong Bullish":
            recommendation, confidence, sentiment, risk_level = "STRONG_BUY", 78, "Very Bullish", "Low"
        elif change_percent > 1.5:
            recommendation, confidence, sentiment, risk_level = "BUY", 68, "Bullish", "Low"
        elif change_percent < -3:
            recommendation, confidence, sentiment, risk_level = "STRONG_SELL", 72, "Very Bearish", "High"
        elif change_percent < -1.5:
            recommendation, confidence, sentiment, risk_level = "SELL", 65, "Bearish", "Medium"
        else:
            recommendation, confidence, sentiment, risk_level = "HOLD", 60, "Neutral", "Low"
            
        support = price * 0.96
        resistance = price * 1.04
        
        result = {
            "technical_analysis": f"{symbol} shows {sentiment} momentum with {technicals['volatility']} volatility. Current trend: {technicals['trend']}. Market phase: {technicals['market_phase']}. {recommendation} recommendation based on technical analysis.",
            "sentiment": sentiment,
            "risk_level": risk_level,
            "recommendation": recommendation,
            "confidence_score": confidence,
            "key_levels": {
                "support": round(support, 2),
                "resistance": round(resistance, 2)
            },
            "price_target": round(price * 1.08, 2) if 'BUY' in recommendation else round(price * 0.92, 2) if 'SELL' in recommendation else round(price, 2),
            "stop_loss": round(support * 0.98, 2)
        }
        
        print(f"✅ Rule-based analysis with confidence_score: {confidence}")
        return result

    def _calculate_technicals(self, price: float, change_percent: float) -> Dict[str, Any]:
        """Enhanced technical indicators calculation"""
        if change_percent > 3:
            momentum = "Strong Bullish"
        elif change_percent > 1:
            momentum = "Bullish"
        elif change_percent < -3:
            momentum = "Strong Bearish"
        elif change_percent < -1:
            momentum = "Bearish"
        else:
            momentum = "Neutral"
            
        volatility = "High" if abs(change_percent) > 2.5 else "Medium" if abs(change_percent) > 1 else "Low"
        
        # Determine market phase
        if abs(change_percent) > 2:
            market_phase = "Trending"
        elif abs(change_percent) > 0.5:
            market_phase = "Active"
        else:
            market_phase = "Consolidating"
            
        return {
            'price_momentum': momentum,
            'volatility': volatility,
            'trend': 'Up' if change_percent > 0 else 'Down',
            'market_phase': market_phase
        }

    def _get_error_response(self, symbol: str, error: str) -> Dict[str, Any]:
        """Enhanced error response"""
        fallback_price = 50.0
        return {
            "symbol": symbol,
            "company_name": f"{symbol} Company",
            "current_price": fallback_price,
            "change": 0.0,
            "percent_change": 0.0,
            "previous_close": fallback_price,
            "volume": 1000000,
            "timestamp": datetime.now().isoformat(),
            "exchange": "NSE Kenya",
            "currency": "KES",
            "data_source": "Error Fallback",
            "ai_enhanced": False,
            "technical_analysis": f"Analysis temporarily unavailable due to: {error}",
            "sentiment": "Neutral",
            "recommendation": "HOLD",
            "risk_level": "Medium",
            "confidence_score": 50,
            "support_level": round(fallback_price * 0.97, 2),
            "resistance_level": round(fallback_price * 1.03, 2),
        }
    
    def scrape_comprehensive_ft_data(self, symbol: str) -> Dict[str, Any]:
        """Comprehensive FT data scraping capturing ALL fields"""
        try:
            url = f"{self.base_url}?s={symbol}:NAI"
            print(f"🔍 Comprehensive scraping from: {url}")
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                'Accept-Language': 'en-US,en;q=0.5',
                'Referer': 'https://www.ft.com/',
                'DNT': '1',
            }
            
            response = requests.get(url, headers=headers, timeout=20)
            print(f"📡 Financial Times response status: {response.status_code}")
            
            if response.status_code != 200:
                print(f"❌ Financial Times returned status: {response.status_code}")
                return None
                
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Save HTML for debugging
            with open(f"ft_comprehensive_{symbol}.html", "w", encoding="utf-8") as f:
                f.write(str(soup))
            print(f"💾 Saved comprehensive HTML: ft_comprehensive_{symbol}.html")
            
            return self._parse_all_ft_fields(soup, symbol)
                
        except Exception as e:
            print(f"❌ Comprehensive FT scraping error: {e}")
            return None

    def _parse_all_ft_fields(self, soup: BeautifulSoup, symbol: str) -> Dict[str, Any]:
        """Parse ALL Financial Times fields comprehensively"""
        ft_data = {}
        
        try:
            # Field mapping for ALL FT fields
            ft_field_mappings = {
                # Price and change data
                'price': 'price_kes',
                'last price': 'price_kes',
                'current price': 'price_kes',
                'close': 'price_kes',
                
                # Change data
                'change': 'todays_change',
                'change today': 'todays_change',
                "today's change": 'todays_change',
                'change %': 'todays_change_pct',
                'change percent': 'todays_change_pct',
                'today change %': 'todays_change_pct',
                
                # OHLC data
                'open': 'open_price',
                'open price': 'open_price',
                'high': 'high_price',
                'day high': 'high_price',
                'low': 'low_price',
                'day low': 'low_price',
                'previous close': 'previous_close',
                
                # Volume data (CORRECTED MAPPING)
                'average volume': 'average_volume',  # This is the trading volume
                'volume': 'shares_traded',  # Current day volume
                'shares traded': 'shares_traded',
                
                # Technical indicators
                '1 year change': 'one_year_change_pct',
                '1 year change %': 'one_year_change_pct',
                'year change': 'one_year_change_pct',
                'beta': 'beta',
                
                # Bid/Offer data
                'bid': 'bid_price',
                'offer': 'offer_price',
                'ask': 'offer_price',
                
                # Market structure
                'shares outstanding': 'shares_outstanding',
                'outstanding shares': 'shares_outstanding',
                'free float': 'free_float',
                'float': 'free_float',
                
                # Valuation metrics
                'p/e': 'pe_ratio',
                'price/earnings': 'pe_ratio',
                'market cap': 'market_cap',
                'market capitalization': 'market_cap',
                'eps': 'eps',
                'earnings per share': 'eps',
                
                # Dividend data
                'annual dividend': 'annual_dividend',
                'dividend': 'annual_dividend',
                'annual div yield': 'annual_dividend_yield',
                'dividend yield': 'annual_dividend_yield',
                'yield': 'annual_dividend_yield',
            }

            # Method 1: Parse all tables comprehensively
            tables = soup.find_all('table')
            for table_idx, table in enumerate(tables):
                rows = table.find_all('tr')
                for row_idx, row in enumerate(rows):
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        header = cells[0].get_text(strip=True).lower()
                        value_cell = cells[1]
                        value_text = value_cell.get_text(strip=True)
                        
                        # Try all field mappings
                        for ft_field, data_field in ft_field_mappings.items():
                            if ft_field in header:
                                parsed_value = self._parse_ft_field_value(value_text, ft_field)
                                if parsed_value is not None:
                                    # Don't override existing values unless we have a better source
                                    if data_field not in ft_data:
                                        ft_data[data_field] = parsed_value
                                        print(f"📊 Table {table_idx+1}.{row_idx+1}: {ft_field} → {parsed_value}")
                                    break

            # Method 2: Parse definition lists and key-value pairs
            dl_elements = soup.find_all(['dl', 'div', 'span'], class_=re.compile('mod-ui-data-list|mod-tearsheet'))
            for element in dl_elements:
                text_content = element.get_text()
                lines = text_content.split('\n')
                
                for i, line in enumerate(lines):
                    line_lower = line.lower().strip()
                    for ft_field, data_field in ft_field_mappings.items():
                        if ft_field in line_lower and data_field not in ft_data:
                            # Look for value in surrounding lines
                            for j in range(max(0, i-2), min(len(lines), i+3)):
                                potential_value = lines[j].strip()
                                if potential_value and not any(key in potential_value.lower() for key in ft_field_mappings.keys()):
                                    parsed_value = self._parse_ft_field_value(potential_value, ft_field)
                                    if parsed_value is not None:
                                        ft_data[data_field] = parsed_value
                                        print(f"📈 Found {ft_field} in text: {parsed_value}")
                                        break

            # Method 3: Comprehensive regex search on entire page
            page_text = soup.get_text()
            
            # Enhanced regex patterns for all FT fields
            regex_patterns = {
                'price_kes': [
                    r'price\s*[:\-]?\s*kes?\s*([\d,]+\.?\d*)',
                    r'kes\s*([\d,]+\.?\d{2})\b',
                    r'last\s+price\s*[:\-]?\s*([\d,]+\.?\d*)',
                ],
                'todays_change': [
                    r'change\s*[:\-]?\s*([+-]?\d+\.?\d*)\s*/\s*([+-]?\d+\.?\d*)%',
                    r"today's change\s*[:\-]?\s*([+-]?\d+\.?\d*)\s*/\s*([+-]?\d+\.?\d*)%",
                ],
                'average_volume': [  # Primary volume field
                    r'average volume\s*[:\-]?\s*([\d,\.]+)(m|k|bn)?',
                    r'avg volume\s*[:\-]?\s*([\d,\.]+)(m|k|bn)?',
                ],
                'shares_traded': [  # Current day volume
                    r'shares traded\s*[:\-]?\s*([\d,\.]+)(m|k|bn)?',
                    r'volume\s*[:\-]?\s*([\d,\.]+)(m|k|bn)?',
                ],
                'beta': [
                    r'beta\s*[:\-]?\s*([\d,]+\.?\d*)',
                ],
                'pe_ratio': [
                    r'p/e\s*[:\-]?\s*([\d,]+\.?\d*)',
                    r'price/earnings\s*[:\-]?\s*([\d,]+\.?\d*)',
                ],
                'market_cap': [
                    r'market cap\s*[:\-]?\s*([\d,\.]+)(m|k|bn)?',
                ],
                'annual_dividend_yield': [
                    r'dividend yield\s*[:\-]?\s*([\d,]+\.?\d*)%',
                    r'yield\s*[:\-]?\s*([\d,]+\.?\d*)%',
                ]
            }

            # Apply regex patterns for missing fields
            for field, patterns in regex_patterns.items():
                if field not in ft_data:
                    for pattern in patterns:
                        match = re.search(pattern, page_text, re.IGNORECASE)
                        if match:
                            try:
                                if field == 'todays_change':
                                    if len(match.groups()) >= 2:
                                        ft_data['todays_change'] = float(match.group(1))
                                        ft_data['todays_change_pct'] = float(match.group(2))
                                else:
                                    value = self._parse_numeric_value(match.group(1), match.group(2) if len(match.groups()) > 1 else None)
                                    if value is not None:
                                        ft_data[field] = value
                                break
                            except (ValueError, IndexError):
                                continue

            # Method 4: Extract company name
            company_elem = soup.find('h1') or soup.find('div', class_=re.compile('company-name|symbol'))
            if company_elem:
                company_text = company_elem.get_text(strip=True)
                company_name = re.sub(r'\s*\([^)]*\)', '', company_text).strip()
                ft_data['company_name'] = company_name
                print(f"🏢 Company: {company_name}")

            # Calculate data quality score
            ft_data['data_quality_score'] = self._calculate_data_quality(ft_data)
            
            # Set critical fields for your existing models
            self._set_critical_fields(ft_data, symbol)
            
            print(f"✅ Comprehensive FT data captured for {symbol}")
            print(f"📊 Data quality score: {ft_data['data_quality_score']}%")
            print(f"📈 Fields captured: {list(ft_data.keys())}")
            
            return ft_data
            
        except Exception as e:
            print(f"❌ Comprehensive parsing failed: {e}")
            import traceback
            traceback.print_exc()
            return None
        
    def _parse_ft_field_value(self, value_text: str, field_type: str):
        """Parse FT field values with comprehensive type handling"""
        try:
            if not value_text or value_text.strip() in ['-', 'N/A', '—', '', 'n/a']:
                return None
            
            text = value_text.strip()
            
            # Handle percentage values
            if '%' in text:
                number_match = re.search(r'([+-]?\d+\.?\d*)%', text)
                if number_match:
                    return float(number_match.group(1))
            
            # Handle change format "X / Y%"
            if '/' in text and 'change' in field_type:
                parts = text.split('/')
                if len(parts) == 2:
                    # Return raw text for special handling
                    return text
            
            # Handle numeric values with multipliers
            number_match = re.search(r'([+-]?\d[\d,\.]*)([mkbn]?)', text, re.IGNORECASE)
            if number_match:
                number_str = number_match.group(1).replace(',', '')
                multiplier = number_match.group(2).lower()
                
                try:
                    number = float(number_str)
                    
                    if multiplier == 'm':
                        return number * 1000000
                    elif multiplier == 'k':
                        return number * 1000
                    elif multiplier == 'bn':
                        return number * 1000000000
                    else:
                        return number
                except ValueError:
                    return None
            
            return None
        except Exception as e:
            print(f"❌ Error parsing '{value_text}' for {field_type}: {e}")
            return None
        

    def _parse_numeric_value(self, number_str: str, multiplier: str = None):
        """Parse numeric values with multiplier support"""
        try:
            if not number_str:
                return None
            
            clean_str = number_str.replace(',', '').strip()
            value = float(clean_str)
            
            if multiplier:
                multiplier = multiplier.lower()
                if multiplier == 'm':
                    return value * 1000000
                elif multiplier == 'k':
                    return value * 1000
                elif multiplier == 'bn':
                    return value * 1000000000
            
            return value
        except ValueError:
            return None

    def _calculate_data_quality(self, ft_data: Dict) -> int:
        """Calculate data quality score based on field completeness"""
        critical_fields = ['price_kes', 'open_price', 'high_price', 'low_price', 'average_volume']
        optional_fields = ['todays_change', 'todays_change_pct', 'previous_close', 'beta', 'pe_ratio']
        
        critical_score = sum(1 for field in critical_fields if field in ft_data and ft_data[field] is not None)
        optional_score = sum(1 for field in optional_fields if field in ft_data and ft_data[field] is not None)
        
        total_score = (critical_score / len(critical_fields)) * 70 + (optional_score / len(optional_fields)) * 30
        return int(total_score)

    def _set_critical_fields(self, ft_data: Dict, symbol: str):
        """Set critical fields required for your existing models"""
        # Ensure we have volume (using average_volume as primary)
        if 'average_volume' in ft_data and ft_data['average_volume']:
            ft_data['volume'] = ft_data['average_volume']
        elif 'shares_traded' in ft_data and ft_data['shares_traded']:
            ft_data['volume'] = ft_data['shares_traded']
        else:
            ft_data['volume'] = self._get_typical_volume(symbol)
        
        # Set close_price from current price
        if 'price_kes' in ft_data:
            ft_data['close_price'] = ft_data['price_kes']
        
        # Calculate change if not available
        if 'todays_change' not in ft_data and 'price_kes' in ft_data and 'previous_close' in ft_data:
            ft_data['todays_change'] = ft_data['price_kes'] - ft_data['previous_close']
            if ft_data['previous_close'] > 0:
                ft_data['todays_change_pct'] = (ft_data['todays_change'] / ft_data['previous_close']) * 100

    def save_comprehensive_data(self, symbol: str):
        """Save all FT data to database"""
        try:
            # Get comprehensive data
            ft_data = self.scrape_comprehensive_ft_data(symbol)
            if not ft_data:
                return None
            
            # Get or create stock
            stock, created = Stock.objects.get_or_create(
                symbol=symbol,
                defaults={
                    'name': ft_data.get('company_name', f"{symbol} Company"),
                    'sector': 'Unknown',
                    'industry': 'Unknown'
                }
            )
            
            # Save raw FT data
            ft_raw_data = FinancialTimesRawData.objects.create(
                stock=stock,
                date=timezone.now().date(),
                **{k: v for k, v in ft_data.items() if hasattr(FinancialTimesRawData, k)}
            )
            
            # Save to StockData (your existing model)
            stock_data = StockData.objects.create(
                stock=stock,
                date=timezone.now().date(),
                open_price=ft_data.get('open_price', 0),
                high_price=ft_data.get('high_price', 0),
                low_price=ft_data.get('low_price', 0),
                close_price=ft_data.get('close_price', 0),
                volume=ft_data.get('volume', 0),
                adjusted_close=ft_data.get('close_price', 0)
            )
            
            # Create technical indicators from FT data
            self._create_ft_technical_indicators(stock, ft_data)
            
            print(f"✅ Comprehensive data saved for {symbol}")
            return {
                'raw_data': ft_raw_data,
                'stock_data': stock_data,
                'technical_indicators': TechnicalIndicator.objects.filter(stock=stock, date=timezone.now().date())
            }
            
        except Exception as e:
            print(f"❌ Error saving comprehensive data: {e}")
            return None

    def _create_ft_technical_indicators(self, stock: Stock, ft_data: Dict):
        """Create technical indicators from FT data"""
        indicators = []
        today = timezone.now().date()
        
        # Beta indicator
        if 'beta' in ft_data and ft_data['beta']:
            indicators.append(
                TechnicalIndicator(
                    stock=stock,
                    date=today,
                    indicator_type='BETA',
                    value=ft_data['beta'],
                    signal='LOW_VOLATILITY' if ft_data['beta'] < 0.8 else 'HIGH_VOLATILITY' if ft_data['beta'] > 1.2 else 'MEDIUM_VOLATILITY'
                )
            )
        
        # Yearly change indicator
        if 'one_year_change_pct' in ft_data and ft_data['one_year_change_pct']:
            indicators.append(
                TechnicalIndicator(
                    stock=stock,
                    date=today,
                    indicator_type='YEARLY_CHANGE_PCT',
                    value=ft_data['one_year_change_pct'],
                    signal=self._get_change_signal(ft_data['one_year_change_pct'])
                )
            )
        
        # Daily change indicator
        if 'todays_change_pct' in ft_data and ft_data['todays_change_pct']:
            indicators.append(
                TechnicalIndicator(
                    stock=stock,
                    date=today,
                    indicator_type='DAILY_CHANGE_PCT',
                    value=ft_data['todays_change_pct'],
                    signal=self._get_change_signal(ft_data['todays_change_pct'])
                )
            )
        
        # P/E Ratio indicator
        if 'pe_ratio' in ft_data and ft_data['pe_ratio']:
            indicators.append(
                TechnicalIndicator(
                    stock=stock,
                    date=today,
                    indicator_type='PE_RATIO',
                    value=ft_data['pe_ratio'],
                    signal='UNDERVALUED' if ft_data['pe_ratio'] < 15 else 'OVERVALUED' if ft_data['pe_ratio'] > 25 else 'FAIR_VALUE'
                )
            )
        
        # Bulk create indicators
        if indicators:
            TechnicalIndicator.objects.bulk_create(indicators, ignore_conflicts=True)
            print(f"📊 Created {len(indicators)} technical indicators")

    def _get_change_signal(self, change_pct: float) -> str:
        """Convert percentage change to signal"""
        if change_pct > 5:
            return 'STRONG_BUY'
        elif change_pct > 2:
            return 'BUY'
        elif change_pct < -5:
            return 'STRONG_SELL'
        elif change_pct < -2:
            return 'SELL'
        return 'HOLD'

    def _generate_enhanced_realistic_data(self, symbol: str) -> tuple:
        """Generate enhanced realistic data - placeholder implementation"""
        return 50.0, 0.0, 1000000
    
    def _get_company_name(self, symbol: str) -> str:
        """Get company name - placeholder implementation"""
        return f"{symbol} Company"


    
    def summarize_report(self, company: str, report_text: str = None, report_url: str = None, symbol: str = None) -> Dict[str, Any]:
        """Summarize annual reports using advanced AI analysis"""
        try:
            print(f"📊 Starting AI-powered report summarization for {company} (Symbol: {symbol})")
            
            # Use symbol if provided, otherwise use company name
            target_company = symbol if symbol else company
            
            # Validate inputs
            if not report_text and not report_url:
                return self._create_error_response(target_company, "No content provided for analysis")
            
            # Process content based on input type
            if report_text:
                print(f"📝 Processing text content for {target_company}")
                content = report_text
            else:
                print(f"🌐 Downloading and processing PDF from: {report_url}")
                content, error = self._download_and_extract_pdf_content(report_url)
                if error:
                    return self._create_error_response(target_company, f"PDF processing failed: {error}")
            
            return self._process_content_with_ai(target_company, content)
            
        except Exception as e:
            print(f"❌ Report summarization error: {e}")
            return self._create_error_response(company, f"Analysis failed: {str(e)}")

    def _download_and_extract_pdf_content(self, pdf_url: str) -> tuple:
        """Download PDF and extract text content"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
                'Accept': 'application/pdf,text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            }
            response = requests.get(pdf_url, headers=headers, timeout=30)
            
            if response.status_code != 200:
                return None, f"HTTP error {response.status_code}"
            
            content_type = response.headers.get('content-type', '').lower()
            if 'pdf' not in content_type:
                return None, f"URL returned {content_type} instead of PDF"
            
            # Extract text from PDF
            pdf_file = io.BytesIO(response.content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            extracted_text = ""
            
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                if text:
                    extracted_text += text + "\n"
            
            print(f"📄 Extracted {len(extracted_text)} characters from PDF")
            
            if not extracted_text.strip():
                return None, "No text content could be extracted from PDF"
                
            return extracted_text, None
            
        except Exception as e:
            return None, f"Download/extraction failed: {str(e)}"

    def _process_content_with_ai(self, company: str, content: str) -> Dict[str, Any]:
        """Process content using advanced AI analysis"""
        try:
            # Clean and validate content
            cleaned_content = self._clean_and_prepare_content(content)
            
            if len(cleaned_content) < 100:
                return self._create_error_response(company, "Content too short for meaningful analysis")
            
            # Generate AI-powered analysis
            print(f"🤖 Using advanced AI analysis for {company}")
            ai_analysis = self._generate_advanced_ai_analysis(cleaned_content, company)
            
            if not ai_analysis:
                return self._create_error_response(company, "AI analysis failed to generate results")
            
            return {
                "company": company,
                **ai_analysis,
                "analysis_source": "Google Vertex AI and Gemini AI",
                "ai_model_used": "GenretiveAdvanced Financial Analysis",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f"❌ AI processing error: {e}")
            return self._create_error_response(company, f"AI processing failed: {str(e)}")

    def _clean_and_prepare_content(self, content: str) -> str:
        """Clean and prepare content for AI analysis"""
        # Remove excessive whitespace and normalize
        content = re.sub(r'\s+', ' ', content)
        
        # Remove common PDF artifacts and noise
        artifacts = [
            r'Page\s*\d+\s*of\s*\d+',
            r'©\s*\d{4}',
            r'Confidential|Proprietary|Internal Use Only',
            r'\n\s*\n\s*\n+',
        ]
        
        for pattern in artifacts:
            content = re.sub(pattern, ' ', content, flags=re.IGNORECASE)
        
        return content.strip()

    def _generate_advanced_ai_analysis(self, text: str, company: str) -> Dict[str, Any]:
        """Generate advanced AI-powered analysis with structured output"""
        try:
            
            optimized_text = self._optimize_content_for_analysis(text)
            
            prompt = f"""
            AS A SENIOR FINANCIAL ANALYST, analyze this annual report for {company} and provide a comprehensive investment analysis.

            CONTENT TO ANALYZE:
            {optimized_text}

            REQUIRED OUTPUT FORMAT:

            EXECUTIVE SUMMARY:
            Provide 2-3 concise paragraphs summarizing the company's overall performance, strategic achievements, and market position. Focus on key financial metrics, operational highlights, and strategic direction.

            KEY FINANCIAL INSIGHTS:
            - Revenue performance and growth trends
            - Profitability metrics and margins  
            - Key balance sheet strengths
            - Cash flow analysis
            - Market share and competitive position
            - Strategic initiatives and investments
            - Operational efficiency metrics
            - Dividend policy and shareholder returns

            INVESTMENT ASSESSMENT:
            Rating: [STRONG_BUY/BUY/HOLD/SELL/STRONG_SELL]
            Confidence: [75-95 based on data quality and clarity]
            Time Horizon: [Short/Medium/Long-term]
            Risk Profile: [Low/Medium/High]

            CRITICAL RISK FACTORS:
            - Market and competitive risks
            - Operational and execution risks
            - Financial and liquidity risks
            - Regulatory and compliance risks
            - Macroeconomic exposure

            VALUATION INSIGHTS:
            - Key valuation metrics mentioned
            - Growth prospects assessment
            - Industry positioning
            - Management quality indicators

            IMPORTANT: Be specific, quantitative, and focus on actionable insights. Base ratings on actual financial data and strategic positioning.
                     :Use plain text only, no markdown, asterisks, or except bold text to indicate a field or title.
        Write in complete sentences with proper capitalization.
            """
            
            response = self.model.generate_content(prompt)
            ai_text = response.text
            
            return self._parse_advanced_ai_response(ai_text, text, company)
            
        except Exception as e:
            print(f"❌ Advanced AI analysis failed: {e}")
            return None

    def _optimize_content_for_analysis(self, text: str) -> str:
        """Optimize content for AI analysis while preserving key information"""
        # If content is very long, use intelligent truncation
        if len(text) > 15000:
            # Keep first 60% (introduction, executive summary) and last 40% (financials, outlook)
            first_part = text[:9000]  # 60% of 15000
            last_part = text[-6000:]  # 40% of 15000
            
            optimized_text = f"{first_part}\n\n[CONTENT CONTINUES...]\n\n{last_part}"
            print(f"📊 Optimized content from {len(text)} to {len(optimized_text)} characters")
            return optimized_text
        
        return text

    def _parse_advanced_ai_response(self, ai_text: str, original_text: str, company: str) -> Dict[str, Any]:
        """Parse advanced AI response with sophisticated extraction"""
        try:
            # Initialize with high-quality defaults
            result = {
                "executive_summary": f"Comprehensive AI analysis of {company} based on annual report review.",
                "key_findings": [
                    "AI-powered financial analysis completed",
                    "Comprehensive risk assessment performed",
                    "Investment rating based on quantitative and qualitative factors"
                ],
                "investment_rating": "HOLD",
                "confidence_score": 80,
                "risk_factors": [
                    "Market volatility and economic conditions",
                    "Industry competition and disruption risks",
                    "Execution and operational challenges"
                ],
                "content_quality": "High",
                "analysis_depth": "Comprehensive"
            }
            
            # Enhanced section extraction with multiple patterns
            sections = self._extract_structured_sections(ai_text)
            
            # Executive Summary
            if 'executive_summary' in sections:
                result["executive_summary"] = self._clean_section_text(sections['executive_summary'])
            
            # Key Findings with financial focus
            if 'key_financial_insights' in sections:
                findings = self._extract_structured_list(sections['key_financial_insights'])
                if findings:
                    result["key_findings"] = findings[:8]
            
            # Investment Assessment
            investment_data = self._extract_investment_assessment(ai_text)
            result.update(investment_data)
            
            # Risk Factors
            if 'critical_risk_factors' in sections:
                risks = self._extract_structured_list(sections['critical_risk_factors'])
                if risks:
                    result["risk_factors"] = risks[:5]
            
            # Content analysis metrics
            content_metrics = self._analyze_content_quality(original_text)
            result.update(content_metrics)
            
            print(f"✅ Advanced AI analysis completed with confidence: {result['confidence_score']}")
            return result
            
        except Exception as e:
            print(f"❌ Advanced AI parsing failed: {e}")
            return self._create_basic_ai_fallback(original_text, company)

    def _extract_structured_sections(self, ai_text: str) -> Dict[str, str]:
        """Extract structured sections from AI response"""
        sections = {}
        section_patterns = {
            'executive_summary': r'EXECUTIVE SUMMARY:?(.*?)(?=KEY FINANCIAL|INVESTMENT ASSESSMENT|CRITICAL RISK|$)',
            'key_financial_insights': r'KEY FINANCIAL INSIGHTS:?(.*?)(?=INVESTMENT ASSESSMENT|CRITICAL RISK|VALUATION|$)',
            'investment_assessment': r'INVESTMENT ASSESSMENT:?(.*?)(?=CRITICAL RISK|VALUATION|$)',
            'critical_risk_factors': r'CRITICAL RISK FACTORS:?(.*?)(?=VALUATION|$)',
            'valuation_insights': r'VALUATION INSIGHTS:?(.*?)(?=$)'
        }
        
        for section_name, pattern in section_patterns.items():
            match = re.search(pattern, ai_text, re.IGNORECASE | re.DOTALL)
            if match:
                sections[section_name] = match.group(1).strip()
        
        return sections

    def _extract_structured_list(self, text: str) -> List[str]:
        """Extract structured list items from text"""
        items = []
        
        # Multiple patterns for list items
        patterns = [
            r'[•\-*]\s*(.*?)(?=\n|$)',
            r'\d+\.\s*(.*?)(?=\n|$)',
            r'-\s*(.*?)(?=\n|$)'
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                if match.strip() and len(match.strip()) > 15:  # Meaningful length
                    items.append(match.strip())
        
        return list(dict.fromkeys(items))  # Remove duplicates

    def _extract_investment_assessment(self, ai_text: str) -> Dict[str, Any]:
        """Extract investment assessment data from AI response"""
        assessment = {
            "investment_rating": "HOLD",
            "confidence_score": 80,
            "risk_profile": "Medium",
            "time_horizon": "Medium-term"
        }
        
        # Extract rating
        rating_match = re.search(r'Rating:\s*(STRONG_BUY|BUY|HOLD|SELL|STRONG_SELL)', ai_text, re.IGNORECASE)
        if rating_match:
            assessment["investment_rating"] = rating_match.group(1).upper()
        
        # Extract confidence score
        confidence_match = re.search(r'Confidence:\s*(\d{2,3})', ai_text, re.IGNORECASE)
        if confidence_match:
            assessment["confidence_score"] = min(int(confidence_match.group(1)), 95)
        else:
            # Fallback: look for numbers in context
            numbers = re.findall(r'\b(7[5-9]|8[0-9]|9[0-5])\b', ai_text)
            if numbers:
                assessment["confidence_score"] = max(map(int, numbers))
        
        # Extract risk profile
        risk_match = re.search(r'Risk Profile:\s*(Low|Medium|High)', ai_text, re.IGNORECASE)
        if risk_match:
            assessment["risk_profile"] = risk_match.group(1).capitalize()
        
        # Extract time horizon
        time_match = re.search(r'Time Horizon:\s*(Short|Medium|Long)-term', ai_text, re.IGNORECASE)
        if time_match:
            assessment["time_horizon"] = time_match.group(1).capitalize() + "-term"
        
        return assessment

    def _analyze_content_quality(self, text: str) -> Dict[str, Any]:
        """Analyze content quality and metrics"""
        word_count = len(text.split())
        
        # Financial content detection
        financial_terms = ['revenue', 'profit', 'growth', 'assets', 'liabilities', 'cash flow', 'dividend']
        financial_score = sum(1 for term in financial_terms if term in text.lower())
        
        # Quality assessment
        if word_count < 500:
            quality = "Limited"
            depth = "Basic"
        elif word_count < 2000:
            quality = "Good" 
            depth = "Moderate"
        elif word_count < 5000:
            quality = "Very Good"
            depth = "Detailed"
        else:
            quality = "Excellent"
            depth = "Comprehensive"
        
        # Adjust based on financial content
        if financial_score >= 5:
            quality = "Finance-Rich " + quality
        
        return {
            "content_length": f"{word_count} words",
            "summary_quality": quality,
            "analysis_depth": depth,
            "financial_content_score": f"{financial_score}/7 key metrics"
        }

    def _clean_section_text(self, text: str) -> str:
        """Clean and format section text"""
        # Remove leading/trailing whitespace and normalize
        text = re.sub(r'\s+', ' ', text.strip())
        
        # Ensure proper sentence structure
        if text and not text.endswith(('.', '!', '?')):
            text += '.'
        
        return text

    def _create_error_response(self, company: str, error_message: str) -> Dict[str, Any]:
        """Create a standardized error response"""
        return {
            "company": company,
            "executive_summary": f"AI analysis unavailable for {company}",
            "key_findings": [f"Analysis failed: {error_message}"],
            "investment_rating": "N/A",
            "confidence_score": 0,
            "risk_factors": ["Technical analysis limitations"],
            "analysis_source": "AI Analysis Failed",
            "ai_model_used": "Unavailable",
            "content_length": "0 words",
            "summary_quality": "Error",
            "timestamp": datetime.now().isoformat()
        }

    def _create_basic_ai_fallback(self, text: str, company: str) -> Dict[str, Any]:
        """Create a basic fallback when advanced parsing fails"""
        word_count = len(text.split())
        
        return {
            "executive_summary": f"AI analysis of {company} annual report. Content processed successfully but detailed parsing encountered limitations.",
            "key_findings": [
                "Annual report content successfully analyzed by AI",
                f"Document contains approximately {word_count} words",
                "Financial and operational data extracted",
                "Comprehensive risk assessment performed"
            ],
            "investment_rating": "HOLD",
            "confidence_score": 70,
            "risk_factors": [
                "Standard market and economic risks apply",
                "Industry-specific competitive pressures",
                "Operational execution challenges"
            ],
            "content_length": f"{word_count} words",
            "summary_quality": "AI Processed",
            "analysis_depth": "Standard"
        }

    
    def generate_financial_plan(self, user_data: Dict[str, Any]) -> Dict[str, Any]:
        """AI-Powered Financial Planning with Kenyan market context"""
        try:
            goal_amount = float(user_data.get('goal_amount', 0))
            timeframe = int(user_data.get('timeframe', 1))
            risk_tolerance = user_data.get('risk_tolerance', 'moderate').lower()
            age = int(user_data.get('age', 35))
            monthly_income = float(user_data.get('monthly_income', user_data.get('income', 0)))

            if goal_amount <= 0 or timeframe <= 0:
                return {"error": "Goal amount and timeframe must be positive", "success": False}

            inflation_rate = 0.065
            expected_returns = {
                'conservative': 0.08,
                'moderate': 0.12,
                'aggressive': 0.16
            }
            annual_return = expected_returns.get(risk_tolerance, 0.12)

            future_goal = goal_amount * ((1 + inflation_rate) ** timeframe)
            monthly_rate = annual_return / 12
            months = timeframe * 12
            monthly_investment = future_goal * monthly_rate / (((1 + monthly_rate) ** months) - 1) if monthly_rate > 0 else future_goal / months
            total_investment = monthly_investment * months
            expected_returns_gain = future_goal - total_investment

        
            if not self.ai_available or not self.model:
                raise Exception("AI model not available")

            prompt = f"""
You are a senior Kenyan financial advisor creating a personalized investment plan.

User Profile:
- Age: {age}
- Monthly Income: KES {monthly_income:,.0f}
- Goal: {user_data.get('goal_name', 'Financial Independence')}
- Target Amount: KES {goal_amount:,.0f}
- Timeframe: {timeframe} years
- Risk Tolerance: {risk_tolerance.capitalize()}

Return ONLY valid JSON with these exact keys:
{{
  "portfolio_allocation": {{"money_market": 0, "bonds": 0, "stocks": 0, "cash": 0}},
  "recommended_stocks": {{"blue_chip": [], "banking": [], "growth": [], "dividend": []}},
  "recommendations": [],
  "milestones": {{"year_1": 0, "year_3": 0, "year_5": null, "final": {round(future_goal, 2)}}}
}}
IMPORTANT: Use plain text only, no markdown, asterisks, or except bold text to indicate a field or title.
Write in complete sentences with proper capitalization.
"""

            response = self.model.generate_content(
                prompt,
                generation_config=self.generation_config,
                safety_settings=self.safety_settings
            )
            raw_json = response.text.strip()

            # Clean code blocks
            if raw_json.startswith("```"):
                raw_json = raw_json.split("```", 2)[1] if "```json" in raw_json else raw_json[3:-3]

            try:
                ai_plan = json.loads(raw_json)
            except:
                ai_plan = {}

    
            allocation = ai_plan.get("portfolio_allocation", {
                'conservative': {'money_market': 40, 'bonds': 40, 'stocks': 15, 'cash': 5},
                'moderate': {'stocks': 50, 'bonds': 30, 'money_market': 15, 'cash': 5},
                'aggressive': {'stocks': 70, 'bonds': 20, 'money_market': 5, 'cash': 5},
            }.get(risk_tolerance, {'stocks': 50, 'bonds': 30, 'money_market': 15, 'cash': 5}))

            stock_recs = ai_plan.get("recommended_stocks", {
                "blue_chip": ["SCOM", "EQTY", "KCB", "EABL"],
                "banking": ["EQTY", "KCB", "COOP", "ABSA"],
                "growth": ["SCOM", "NCBA"],
                "dividend": ["EABL", "BAT", "KCB"]
            })

            recommendations = ai_plan.get("recommendations", [
                f"Invest KES {monthly_investment:,.0f} monthly for {timeframe} years",
                f"Target {allocation.get('stocks', 50)}% in NSE stocks",
                "Diversify across blue-chip and dividend stocks",
                "Keep emergency fund in money market",
                "Rebalance every 6 months"
            ])

            milestones = ai_plan.get("milestones", {
                "year_1": round(monthly_investment * 12 * (1 + annual_return * 0.8), 2),
                "year_3": round(monthly_investment * 36 * (1 + annual_return * 2.2), 2) if timeframe >= 3 else None,
                "year_5": round(monthly_investment * 60 * (1 + annual_return * 3.8), 2) if timeframe >= 5 else None,
                "final": round(future_goal, 2)
            })

            return {
                "success": True,
                "calculations": {
                    "inflation_adjusted_goal": round(future_goal, 2),
                    "monthly_investment_required": round(monthly_investment, 2),
                    "total_investment": round(total_investment, 2),
                    "expected_returns": round(expected_returns_gain, 2),
                    "expected_annual_return": f"{annual_return * 100:.1f}%",
                },
                "portfolio_allocation": allocation,
                "recommended_stocks": stock_recs,
                "recommendations": recommendations,
                "milestones": milestones,
                "currency": "KES",
                "timestamp": datetime.now().isoformat(),
                "ai_generated": True
            }

        except Exception as e:
            logger.exception("Financial plan generation failed")
            return {"error": f"Failed: {str(e)}", "success": False}

# Global instance
market_agent = MarketPrefectAgent()
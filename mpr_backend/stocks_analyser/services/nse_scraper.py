import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import time
import logging
from typing import List, Dict, Optional
from decimal import Decimal

logger = logging.getLogger(__name__)

class NSEScraper:
    """
    Enhanced Scraper for Nairobi Securities Exchange data
    """
    
    BASE_URL = "https://www.nse.co.ke"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
        })
        self.last_request_time = 0
        self.min_request_interval = 3  # 3 seconds between requests
    
    def _rate_limit(self):
        """Implement rate limiting to be respectful to NSE servers"""
        current_time = time.time()
        time_since_last_request = current_time - self.last_request_time
        
        if time_since_last_request < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last_request
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def get_stock_quote(self, symbol: str) -> Optional[Dict]:
        """
        Get stock data for a specific symbol with aggressive scraping
        """
        self._rate_limit()
        
        try:
            symbol = symbol.upper()
            
            # First try direct stock details with enhanced scraping
            details = self.get_stock_details(symbol)
            if details and details.get('current_price'):
                return details
            
            # If direct details fail, try live market data search
            logger.info(f"Trying market page search for {symbol}")
            market_data = self.get_live_market_data()
            for stock in market_data:
                if stock['symbol'].upper() == symbol:
                    return stock
            
            logger.warning(f"Could not fetch data for {symbol} after all methods")
            return None
            
        except Exception as e:
            logger.error(f"Error getting quote for {symbol}: {e}")
            return None
    
    def get_live_market_data(self) -> List[Dict]:
        """
        Scrape live market data from NSE
        """
        self._rate_limit()
        
        try:
            # NSE live market page
            url = f"{self.BASE_URL}/live-market/"
            logger.info(f"Scraping live market data from: {url}")
            response = self.session.get(url, timeout=15)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            stocks_data = []
            
            # Try multiple table selectors
            table_selectors = [
                'table.live-trading-data',
                'table.market-data', 
                'table.trading-data',
                'table.data-table',
                'table.stock-table',
                'table'
            ]
            
            table = None
            for selector in table_selectors:
                table = soup.select_one(selector)
                if table:
                    logger.info(f"Found table with selector: {selector}")
                    break
            
            if not table:
                logger.warning("Could not find market data table on NSE website")
                return []
            
            # Parse table rows
            rows = table.find('tbody').find_all('tr') if table.find('tbody') else table.find_all('tr')[1:]
            
            for i, row in enumerate(rows):
                try:
                    cols = row.find_all('td')
                    if len(cols) < 3:  # Need at least symbol and price
                        continue
                    
                    # Extract symbol (usually first column)
                    symbol_elem = cols[0].find('a') or cols[0]
                    symbol = symbol_elem.text.strip()
                    
                    if not symbol or len(symbol) > 10:  # Filter invalid symbols
                        continue
                    
                    # Extract price data (try different column positions)
                    price = None
                    change = None
                    percent_change = None
                    volume = None
                    
                    # Try different column configurations
                    for j in range(1, min(6, len(cols))):
                        text = cols[j].text.strip()
                        if not price and self._looks_like_price(text):
                            price = self._parse_decimal(text)
                        elif not change and self._looks_like_change(text):
                            change = self._parse_decimal(text)
                        elif not percent_change and '%' in text:
                            percent_change = self._parse_decimal(text)
                        elif not volume and self._looks_like_volume(text):
                            volume = self._parse_int(text)
                    
                    # Only add if we have valid price data
                    if price:
                        stock_data = {
                            'symbol': symbol,
                            'name': self._get_company_name(symbol),
                            'current_price': price,
                            'change': change,
                            'percent_change': percent_change,
                            'volume': volume,
                            'timestamp': datetime.now(),
                            'exchange': 'NSE Kenya',
                            'currency': 'KES',
                            'data_source': 'NSE Live Market'
                        }
                        stocks_data.append(stock_data)
                        
                except Exception as e:
                    logger.debug(f"Error parsing row {i}: {e}")
                    continue
            
            logger.info(f"Successfully scraped {len(stocks_data)} stocks from NSE")
            return stocks_data
            
        except requests.RequestException as e:
            logger.error(f"Network error scraping NSE: {e}")
            return []
        except Exception as e:
            logger.error(f"Unexpected error scraping NSE: {e}")
            return []
    
    def get_stock_details(self, symbol: str) -> Optional[Dict]:
        """
        Get detailed information for a specific stock with aggressive scraping
        """
        self._rate_limit()
        
        try:
            symbol = symbol.upper()
            
            # Expanded list of possible NSE Kenya URL patterns
            urls_to_try = [
                f"{self.BASE_URL}/listed-companies/{symbol}",
                f"{self.BASE_URL}/security/{symbol}",
                f"{self.BASE_URL}/live-market/security/{symbol}",
                f"{self.BASE_URL}/market/security/{symbol}",
                f"{self.BASE_URL}/trading/security/{symbol}",
                f"{self.BASE_URL}/shares/{symbol}",
                f"{self.BASE_URL}/equities/{symbol}",
                f"{self.BASE_URL}/company/{symbol}",
                f"{self.BASE_URL}/stock/{symbol}",
            ]
            
            for url in urls_to_try:
                try:
                    logger.info(f"Trying URL: {url}")
                    response = self.session.get(url, timeout=15)
                    
                    if response.status_code == 200:
                        soup = BeautifulSoup(response.content, 'html.parser')
                        
                        # Try multiple scraping strategies
                        details = self._extract_comprehensive_details(soup, symbol)
                        if details:
                            logger.info(f"Successfully extracted details for {symbol} from {url}")
                            return details
                        else:
                            logger.warning(f"Found page but couldn't extract data from {url}")
                            
                except requests.RequestException as e:
                    logger.debug(f"Request failed for {url}: {e}")
                    continue
            
            logger.warning(f"Could not fetch details for {symbol} after trying all URLs")
            return None
            
        except Exception as e:
            logger.error(f"Error fetching stock details for {symbol}: {e}")
            return None
    
    def _extract_comprehensive_details(self, soup, symbol: str) -> Optional[Dict]:
        """
        Extract stock details using multiple parsing strategies
        """
        try:
            details = {
                'symbol': symbol,
                'timestamp': datetime.now(),
                'exchange': 'NSE Kenya',
                'currency': 'KES'
            }
            
            # Strategy 1: Look for common financial data patterns
            price_data = self._extract_price_data(soup)
            if price_data:
                details.update(price_data)
            
            # Strategy 2: Look for company information
            company_info = self._extract_company_info(soup, symbol)
            if company_info:
                details.update(company_info)
            
            # Strategy 3: Look for table-based data
            table_data = self._extract_table_data(soup)
            if table_data:
                details.update(table_data)
            
            # Strategy 4: Look for meta tags and hidden data
            meta_data = self._extract_meta_data(soup)
            if meta_data:
                details.update(meta_data)
            
            # Only return if we found at least some meaningful data
            if len(details) > 4:  # More than just symbol, timestamp, exchange, currency
                details['data_source'] = 'NSE Direct Page'
                return details
            else:
                return None
                
        except Exception as e:
            logger.error(f"Error extracting comprehensive details: {e}")
            return None
    
    def _extract_price_data(self, soup) -> Dict:
        """Extract price-related data using multiple selectors"""
        price_data = {}
        
        # Common price element selectors
        price_selectors = [
            '.current-price', '.price', '.last-price', '.close-price',
            '.market-price', '.stock-price', '.value', '#price', '#currentPrice',
            '[data-field="price"]', '[data-type="price"]', '.latest-price',
            '.trade-price', '.security-price'
        ]
        
        for selector in price_selectors:
            element = soup.select_one(selector)
            if element:
                price = self._parse_decimal(element.text.strip())
                if price:
                    price_data['current_price'] = price
                    break
        
        # Change and percentage change
        change_selectors = ['.change', '.price-change', '.change-amount', '.diff', '.change-value']
        percent_selectors = ['.change-percent', '.percent-change', '.change-pct', '.pct-change']
        
        for selector in change_selectors:
            element = soup.select_one(selector)
            if element:
                change = self._parse_decimal(element.text.strip())
                if change:
                    price_data['change'] = change
                    break
        
        for selector in percent_selectors:
            element = soup.select_one(selector)
            if element:
                percent = self._parse_decimal(element.text.strip())
                if percent:
                    price_data['percent_change'] = percent
                    break
        
        # High/Low prices
        high_price = self._extract_value(soup, 'high', 'high-price', 'day-high', 'max-price')
        low_price = self._extract_value(soup, 'low', 'low-price', 'day-low', 'min-price')
        open_price = self._extract_value(soup, 'open', 'open-price', 'opening-price')
        
        if high_price:
            price_data['high'] = high_price
        if low_price:
            price_data['low'] = low_price
        if open_price:
            price_data['open'] = open_price
        
        return price_data
    
    def _extract_company_info(self, soup, symbol: str) -> Dict:
        """Extract company name and basic information"""
        company_info = {}
        
        # Company name selectors
        name_selectors = [
            'h1', 'h2', '.company-name', '.security-name', '.stock-name',
            '.title', '.header', '[itemprop="name"]', '.name', '.instrument-name'
        ]
        
        for selector in name_selectors:
            element = soup.select_one(selector)
            if element and element.text.strip():
                # Filter out generic titles
                text = element.text.strip()
                if (text.lower() not in ['home', 'nse', 'market', 'trading', 'security'] 
                    and len(text) > 3 and symbol.upper() in text.upper()):
                    company_info['name'] = text
                    break
        
        # If no name found, use our known company names
        if 'name' not in company_info:
            company_info['name'] = self._get_company_name(symbol)
        
        # Volume data
        volume = self._extract_value(soup, 'volume', 'trade-volume', 'quantity', 'traded-volume')
        if volume:
            company_info['volume'] = volume
        
        return company_info
    
    def _extract_table_data(self, soup) -> Dict:
        """Extract data from tables (common in financial sites)"""
        table_data = {}
        
        # Look for financial data tables
        tables = soup.find_all('table')
        
        for table in tables:
            try:
                rows = table.find_all('tr')
                for row in rows:
                    cells = row.find_all(['td', 'th'])
                    if len(cells) >= 2:
                        label = cells[0].text.strip().lower()
                        value = cells[1].text.strip()
                        
                        # Map common labels to our data fields
                        if 'previous' in label and 'close' in label:
                            table_data['previous_close'] = self._parse_decimal(value)
                        elif 'market' in label and 'cap' in label:
                            table_data['market_cap'] = self._parse_decimal(value)
                        elif 'p/e' in label or 'pe' in label:
                            table_data['pe_ratio'] = self._parse_decimal(value)
                        elif 'volume' in label:
                            table_data['volume'] = self._parse_int(value)
                        elif 'high' in label:
                            table_data['high'] = self._parse_decimal(value)
                        elif 'low' in label:
                            table_data['low'] = self._parse_decimal(value)
                        elif 'open' in label:
                            table_data['open'] = self._parse_decimal(value)
                        elif 'last' in label and 'price' in label:
                            table_data['current_price'] = self._parse_decimal(value)
                        elif 'change' in label:
                            if '%' in value:
                                table_data['percent_change'] = self._parse_decimal(value)
                            else:
                                table_data['change'] = self._parse_decimal(value)
                                
            except Exception as e:
                logger.debug(f"Error parsing table row: {e}")
                continue
        
        return table_data
    
    def _extract_meta_data(self, soup) -> Dict:
        """Extract data from meta tags and data attributes"""
        meta_data = {}
        
        # Look for meta tags with financial data
        meta_tags = soup.find_all('meta')
        for meta in meta_tags:
            name = meta.get('name', '').lower() or meta.get('property', '').lower()
            content = meta.get('content', '')
            
            if 'price' in name:
                price = self._parse_decimal(content)
                if price:
                    meta_data['current_price'] = price
            elif 'company' in name and 'name' in name:
                meta_data['name'] = content
        
        # Look for data attributes
        data_elements = soup.find_all(attrs={"data-price": True})
        for element in data_elements:
            price = self._parse_decimal(element['data-price'])
            if price:
                meta_data['current_price'] = price
                break
        
        return meta_data
    
    def _extract_value(self, soup, *class_names):
        """Enhanced value extraction with multiple strategies"""
        # Try class names first
        for class_name in class_names:
            element = soup.find(class_=class_name)
            if element:
                value = self._parse_decimal(element.text.strip())
                if value is not None:
                    return value
        
        # Try data attributes
        for attr_name in class_names:
            element = soup.find(attrs={f"data-{attr_name}": True})
            if element:
                value = self._parse_decimal(element[f"data-{attr_name}"])
                if value is not None:
                    return value
        
        # Try ID selectors
        for id_name in class_names:
            element = soup.find(id=id_name)
            if element:
                value = self._parse_decimal(element.text.strip())
                if value is not None:
                    return value
        
        return None
    
    def _get_company_name(self, symbol: str) -> str:
        """Get company name from known Kenyan stocks"""
        kenyan_companies = {
            'SCOM': 'Safaricom PLC',
            'EQTY': 'Equity Group Holdings',
            'KCB': 'KCB Group',
            'COOP': 'Co-operative Bank of Kenya',
            'EABL': 'East African Breweries PLC',
            'ABSA': 'Absa Bank Kenya',
            'NCBA': 'NCBA Group PLC',
            'DTK': 'Diamond Trust Bank Kenya',
            'SCBK': 'Standard Chartered Bank Kenya',
            'BBK': 'Britam Holdings PLC',
        }
        return kenyan_companies.get(symbol, f"{symbol} PLC")
    
    def _looks_like_price(self, text: str) -> bool:
        """Check if text looks like a price"""
        if not text:
            return False
        clean = text.replace(',', '').replace('KES', '').strip()
        try:
            float(clean)
            return True
        except:
            return False
    
    def _looks_like_change(self, text: str) -> bool:
        """Check if text looks like a price change"""
        if not text:
            return False
        return any(char in text for char in ['+', '-']) and '%' not in text
    
    def _looks_like_volume(self, text: str) -> bool:
        """Check if text looks like volume"""
        if not text:
            return False
        clean = text.replace(',', '').strip()
        try:
            num = int(clean)
            return num > 1000  # Reasonable volume threshold
        except:
            return False
    
    def _parse_decimal(self, value: str) -> Optional[Decimal]:
        """Parse string to Decimal, handling various formats"""
        try:
            if not value:
                return None
            # Remove commas, spaces, currency symbols, and parentheses
            clean_value = (value.replace(',', '')
                             .replace(' ', '')
                             .replace('KES', '')
                             .replace('%', '')
                             .replace('(', '')
                             .replace(')', '')
                             .strip())
            if clean_value in ['', '-', 'N/A', 'NIL', 'NAN']:
                return None
            return Decimal(clean_value)
        except:
            return None
    
    def _parse_int(self, value: str) -> Optional[int]:
        """Parse string to int"""
        try:
            clean_value = value.replace(',', '').replace(' ', '').strip()
            if clean_value in ['', '-', 'N/A']:
                return None
            return int(float(clean_value))
        except:
            return None
# # mpr_backend/stocks_analyser/services/nse_scraper.py
# import requests
# from bs4 import BeautifulSoup
# from datetime import datetime, timedelta
# import time
# import logging
# from typing import List, Dict, Optional
# from decimal import Decimal

# logger = logging.getLogger(__name__)

# class NSEScraper:
#     """
#     Scraper for Nairobi Securities Exchange data
#     """
    
#     BASE_URL = "https://www.nse.co.ke"
    
#     def __init__(self):
#         self.session = requests.Session()
#         self.session.headers.update({
#             'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
#             'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
#             'Accept-Language': 'en-US,en;q=0.5',
#         })
#         self.last_request_time = 0
#         self.min_request_interval = 3  # 3 seconds between requests
    
#     def _rate_limit(self):
#         """Implement rate limiting"""
#         current_time = time.time()
#         time_since_last_request = current_time - self.last_request_time
        
#         if time_since_last_request < self.min_request_interval:
#             sleep_time = self.min_request_interval - time_since_last_request
#             time.sleep(sleep_time)
        
#         self.last_request_time = time.time()
    
#     def get_stock_quote(self, symbol: str) -> Optional[Dict]:
#         """
#         Get stock data for a specific symbol
#         """
#         self._rate_limit()
        
#         try:
#             # Try to get data from live market page
#             market_data = self.get_live_market_data()
            
#             # Find our symbol in the market data
#             for stock in market_data:
#                 if stock['symbol'].upper() == symbol.upper():
#                     return stock
            
#             # If not found in live data, try detailed page
#             return self.get_stock_details(symbol)
            
#         except Exception as e:
#             logger.error(f"Error getting quote for {symbol}: {e}")
#             return None
    
#     def get_live_market_data(self) -> List[Dict]:
#         """
#         Scrape live market data from NSE
#         """
#         self._rate_limit()
        
#         try:
#             # NSE live market page
#             url = f"{self.BASE_URL}/live-market/"
#             response = self.session.get(url, timeout=15)
#             response.raise_for_status()
            
#             soup = BeautifulSoup(response.content, 'html.parser')
#             stocks_data = []
            
#             # Common table patterns in financial websites
#             table_selectors = [
#                 'table.live-trading-data',
#                 'table.market-data', 
#                 'table.trading-data',
#                 'table.data-table',
#                 'table'
#             ]
            
#             table = None
#             for selector in table_selectors:
#                 table = soup.select_one(selector)
#                 if table:
#                     break
            
#             if not table:
#                 logger.warning("Could not find market data table")
#                 return self._get_fallback_data()
            
#             # Parse table rows
#             rows = table.find('tbody').find_all('tr') if table.find('tbody') else table.find_all('tr')[1:]
            
#             for row in rows:
#                 try:
#                     cols = row.find_all('td')
#                     if len(cols) < 5:
#                         continue
                    
#                     # Extract basic stock info
#                     symbol_elem = cols[0].find('a') or cols[0]
#                     symbol = symbol_elem.text.strip()
                    
#                     stock_data = {
#                         'symbol': symbol,
#                         'name': cols[1].text.strip() if len(cols) > 1 else symbol,
#                         'current_price': self._parse_decimal(cols[2].text.strip()),
#                         'change': self._parse_decimal(cols[3].text.strip()),
#                         'percent_change': self._parse_decimal(cols[4].text.strip()),
#                         'volume': self._parse_int(cols[5].text.strip()) if len(cols) > 5 else None,
#                         'timestamp': datetime.now(),
#                         'exchange': 'NSE Kenya',
#                         'currency': 'KES'
#                     }
                    
#                     # Only add if we have valid price data
#                     if stock_data['current_price']:
#                         stocks_data.append(stock_data)
                        
#                 except Exception as e:
#                     logger.debug(f"Error parsing row: {e}")
#                     continue
            
#             logger.info(f"Successfully scraped {len(stocks_data)} stocks")
#             return stocks_data
            
#         except Exception as e:
#             logger.error(f"Error scraping NSE: {e}")
#             return self._get_fallback_data()
    
#     def get_stock_details(self, symbol: str) -> Optional[Dict]:
#         """
#         Get detailed information for a specific stock
#         """
#         self._rate_limit()
        
#         try:
#             # Try company profile page
#             urls_to_try = [
#                 f"{self.BASE_URL}/listed-companies/{symbol}",
#                 f"{self.BASE_URL}/security/{symbol}",
#             ]
            
#             for url in urls_to_try:
#                 try:
#                     response = self.session.get(url, timeout=15)
#                     if response.status_code == 200:
#                         soup = BeautifulSoup(response.content, 'html.parser')
                        
#                         # Try to extract company name
#                         name_selectors = ['h1.company-name', '.security-name', 'title']
#                         company_name = symbol
#                         for selector in name_selectors:
#                             elem = soup.select_one(selector)
#                             if elem:
#                                 company_name = elem.text.strip()
#                                 break
                        
#                         return {
#                             'symbol': symbol,
#                             'name': company_name,
#                             'current_price': None,  # Would need specific price element
#                             'change': None,
#                             'percent_change': None,
#                             'volume': None,
#                             'timestamp': datetime.now(),
#                             'exchange': 'NSE Kenya',
#                             'currency': 'KES',
#                             'note': 'Basic company info only'
#                         }
                        
#                 except requests.RequestException:
#                     continue
            
#             return None
            
#         except Exception as e:
#             logger.error(f"Error fetching details for {symbol}: {e}")
#             return None
    
#     # def _get_fallback_data(self) -> List[Dict]:
#     #     """Provide fallback data when scraping fails"""
#     #     kenyan_stocks = [
#     #         {'symbol': 'SCOM', 'name': 'Safaricom PLC', 'base_price': 25.75},
#     #         {'symbol': 'EQTY', 'name': 'Equity Group Holdings', 'base_price': 42.30},
#     #         {'symbol': 'KCB', 'name': 'KCB Group', 'base_price': 45.80},
#     #         {'symbol': 'COOP', 'name': 'Co-operative Bank', 'base_price': 12.45},
#     #         {'symbol': 'EABL', 'name': 'East African Breweries', 'base_price': 145.50},
#     #     ]
        
#     #     import random
#     #     stocks_data = []
        
#     #     for stock in kenyan_stocks:
#     #         change_percent = random.uniform(-2.5, 3.0)
#     #         change_amount = stock['base_price'] * (change_percent / 100)
#     #         current_price = stock['base_price'] + change_amount
            
#     #         stocks_data.append({
#     #             'symbol': stock['symbol'],
#     #             'name': stock['name'],
#     #             'current_price': round(current_price, 2),
#     #             'change': round(change_amount, 2),
#     #             'percent_change': round(change_percent, 2),
#     #             'volume': random.randint(500000, 2000000),
#     #             'timestamp': datetime.now(),
#     #             'exchange': 'NSE Kenya',
#     #             'currency': 'KES',
#     #             'note': 'Simulated data - NSE scraping unavailable'
#     #         })
        
#     #     return stocks_data
    
#     def _parse_decimal(self, value: str) -> Optional[Decimal]:
#         """Parse string to Decimal"""
#         try:
#             clean_value = value.replace(',', '').replace('KES', '').replace('%', '').strip()
#             if clean_value in ['', '-', 'N/A', 'NIL']:
#                 return None
#             return Decimal(clean_value)
#         except:
#             return None
    
#     def _parse_int(self, value: str) -> Optional[int]:
#         """Parse string to int"""
#         try:
#             clean_value = value.replace(',', '').strip()
#             if clean_value in ['', '-', 'N/A']:
#                 return None
#             return int(float(clean_value))
#         except:
#             return None
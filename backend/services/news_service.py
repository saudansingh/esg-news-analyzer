"""
News Service
Handles fetching news articles from various APIs
"""

import os
import requests
import logging
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from urllib.parse import urlencode
import time
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


class NewsService:
    """Service for fetching news articles from various sources"""
    
    def __init__(self):
        self.news_api_key = os.getenv('NEWS_API_KEY')
        self.gnews_api_key = os.getenv('GNEWS_API_KEY')
        self.news_api_base_url = 'https://newsapi.org/v2'
        self.gnews_base_url = 'https://gnews.io/api/v4'
        
        # Rate limiting
        self.last_request_time = 0
        self.min_request_interval = 1.0  # seconds between requests
    
    def _rate_limit(self):
        """Implement rate limiting"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.min_request_interval:
            sleep_time = self.min_request_interval - time_since_last
            time.sleep(sleep_time)
        
        self.last_request_time = time.time()
    
    def fetch_newsapi_articles(self, company_name: str, days: int = 7) -> List[Dict[str, Any]]:
        """Fetch articles using NewsAPI"""
        if not self.news_api_key:
            logger.warning("NewsAPI key not configured")
            return []
        
        try:
            self._rate_limit()
            
            # Calculate date range
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            # Build query with ESG-related keywords
            esg_keywords = [
                'ESG', 'environmental', 'social', 'governance',
                'sustainability', 'climate', 'carbon', 'renewable',
                'diversity', 'ethics', 'compliance', 'green',
                'sustainable', 'environment', 'social responsibility'
            ]
            
            # Create search queries
            queries = [
                f'"{company_name}" AND ("ESG" OR "sustainability")',
                f'"{company_name}" AND ("environmental" OR "climate")',
                f'"{company_name}" AND ("social" OR "governance")',
                f'"{company_name}" AND ("green" OR "renewable")'
            ]
            
            all_articles = []
            seen_urls = set()
            
            for query in queries:
                params = {
                    'q': query,
                    'from': start_date.strftime('%Y-%m-%d'),
                    'to': end_date.strftime('%Y-%m-%d'),
                    'sortBy': 'publishedAt',
                    'language': 'en',
                    'pageSize': 20,
                    'apiKey': self.news_api_key
                }
                
                url = f"{self.news_api_base_url}/everything"
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                
                data = response.json()
                
                if data.get('status') == 'ok' and data.get('articles'):
                    for article in data['articles']:
                        # Skip duplicate URLs
                        if article.get('url') in seen_urls:
                            continue
                        seen_urls.add(article.get('url'))
                        
                        # Extract full content if possible
                        content = self._extract_content(article.get('url'))
                        
                        processed_article = {
                            'title': article.get('title', ''),
                            'description': article.get('description', ''),
                            'content': content or article.get('description', ''),
                            'source': article.get('source', {}).get('name', 'Unknown'),
                            'author': article.get('author'),
                            'published_at': self._parse_date(article.get('publishedAt')),
                            'url': article.get('url'),
                            'image_url': article.get('urlToImage'),
                            'company_name': company_name,
                            'tags': self._extract_tags(article.get('title', '') + ' ' + article.get('description', ''))
                        }
                        
                        all_articles.append(processed_article)
                
                # Small delay between queries
                time.sleep(0.5)
            
            logger.info(f"Fetched {len(all_articles)} articles from NewsAPI for {company_name}")
            return all_articles
            
        except requests.exceptions.RequestException as e:
            logger.error(f"NewsAPI request failed: {e}")
            return []
        except Exception as e:
            logger.error(f"Error fetching from NewsAPI: {e}")
            return []
    
    def fetch_gnews_articles(self, company_name: str, days: int = 7) -> List[Dict[str, Any]]:
        """Fetch articles using GNews API"""
        if not self.gnews_api_key:
            logger.warning("GNews API key not configured")
            return []
        
        try:
            self._rate_limit()
            
            # Build query with ESG-related keywords
            esg_query = f'"{company_name}" ESG sustainability environmental social governance'
            
            params = {
                'q': esg_query,
                'lang': 'en',
                'country': 'us',
                'max': 20,
                'apikey': self.gnews_api_key
            }
            
            url = f"{self.gnews_base_url}/search"
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            
            data = response.json()
            
            articles = []
            if data.get('articles'):
                for article in data['articles']:
                    # Extract full content if possible
                    content = self._extract_content(article.get('url'))
                    
                    processed_article = {
                        'title': article.get('title', ''),
                        'description': article.get('description', ''),
                        'content': content or article.get('description', ''),
                        'source': article.get('source', {}).get('name', 'Unknown'),
                        'author': article.get('source', {}).get('name'),
                        'published_at': self._parse_date(article.get('publishedAt')),
                        'url': article.get('url'),
                        'image_url': article.get('image'),
                        'company_name': company_name,
                        'tags': self._extract_tags(article.get('title', '') + ' ' + article.get('description', ''))
                    }
                    
                    articles.append(processed_article)
            
            logger.info(f"Fetched {len(articles)} articles from GNews for {company_name}")
            return articles
            
        except requests.exceptions.RequestException as e:
            logger.error(f"GNews API request failed: {e}")
            return []
        except Exception as e:
            logger.error(f"Error fetching from GNews: {e}")
            return []
    
    def _extract_content(self, url: str) -> Optional[str]:
        """Extract full content from article URL"""
        try:
            self._rate_limit()
            
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Try common content selectors
            content_selectors = [
                'article',
                '.article-content',
                '.post-content',
                '.entry-content',
                '.content',
                'main',
                '.story-body'
            ]
            
            content = None
            for selector in content_selectors:
                element = soup.select_one(selector)
                if element:
                    content = element.get_text(strip=True)
                    break
            
            # Fallback to body if no specific content found
            if not content:
                content = soup.get_text(strip=True)
            
            # Clean up content
            lines = [line.strip() for line in content.split('\n') if line.strip()]
            content = ' '.join(lines[:10])  # Limit to first 10 lines
            
            return content if len(content) > 100 else None
            
        except Exception as e:
            logger.debug(f"Failed to extract content from {url}: {e}")
            return None
    
    def _parse_date(self, date_str: str) -> datetime:
        """Parse date string from API response"""
        try:
            # Handle different date formats
            if date_str:
                # NewsAPI format: 2023-12-01T10:30:00Z
                if 'T' in date_str:
                    return datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                # GNews format: 2023-12-01 10:30:00
                else:
                    return datetime.strptime(date_str, '%Y-%m-%d %H:%M:%S')
        except Exception as e:
            logger.warning(f"Failed to parse date {date_str}: {e}")
        
        return datetime.utcnow()
    
    def _extract_tags(self, text: str) -> List[str]:
        """Extract relevant tags from text"""
        esg_keywords = [
            'ESG', 'environmental', 'social', 'governance',
            'sustainability', 'climate', 'carbon', 'renewable',
            'diversity', 'ethics', 'compliance', 'green',
            'sustainable', 'environment', 'responsibility',
            'emissions', 'energy', 'pollution', 'waste',
            'human rights', 'labor', 'community', 'safety',
            'board', 'corruption', 'transparency', 'risk'
        ]
        
        text_lower = text.lower()
        tags = []
        
        for keyword in esg_keywords:
            if keyword.lower() in text_lower:
                tags.append(keyword)
        
        return list(set(tags))  # Remove duplicates
    
    def fetch_articles(self, company_name: str, days: int = 7) -> List[Dict[str, Any]]:
        """Fetch articles from all available sources"""
        all_articles = []
        
        # Try NewsAPI first
        if self.news_api_key:
            articles = self.fetch_newsapi_articles(company_name, days)
            all_articles.extend(articles)
        
        # Try GNews as backup
        if self.gnews_api_key:
            articles = self.fetch_gnews_articles(company_name, days)
            all_articles.extend(articles)
        
        # Remove duplicates based on URL and title
        unique_articles = []
        seen_urls = set()
        seen_titles = set()
        
        for article in all_articles:
            url = article.get('url', '')
            title = article.get('title', '')
            
            if url not in seen_urls and title not in seen_titles:
                seen_urls.add(url)
                seen_titles.add(title)
                unique_articles.append(article)
        
        logger.info(f"Fetched {len(unique_articles)} unique articles for {company_name}")
        return unique_articles
    
    def get_demo_articles(self, company_name: str) -> List[Dict[str, Any]]:
        """Get demo articles when API keys are not available"""
        demo_articles = [
            {
                'title': f'{company_name} Announces New Sustainability Initiative',
                'description': f'{company_name} launches comprehensive environmental program to reduce carbon footprint by 50% by 2030.',
                'content': f'{company_name} announced today a groundbreaking sustainability initiative aimed at significantly reducing its environmental impact. The program includes investments in renewable energy, waste reduction, and sustainable sourcing practices. Company executives emphasized that this initiative aligns with their commitment to environmental stewardship and long-term value creation for stakeholders.',
                'source': 'Business News Daily',
                'author': 'Sarah Johnson',
                'published_at': datetime.utcnow() - timedelta(days=1),
                'url': f'https://example.com/{company_name.lower()}-sustainability',
                'image_url': None,
                'company_name': company_name,
                'tags': ['sustainability', 'environmental', 'carbon', 'renewable']
            },
            {
                'title': f'{company_name} Faces Governance Questions Over Executive Compensation',
                'description': f'Shareholders raise concerns about {company_name}\'s executive pay structure and board oversight.',
                'content': f'In a recent shareholder meeting, {company_name} faced tough questions regarding its executive compensation policies. Institutional investors expressed concerns about the alignment between executive pay and performance metrics. The company\'s board has pledged to review the compensation structure and provide greater transparency in governance practices.',
                'source': 'Financial Times',
                'author': 'Michael Chen',
                'published_at': datetime.utcnow() - timedelta(days=2),
                'url': f'https://example.com/{company_name.lower()}-governance',
                'image_url': None,
                'company_name': company_name,
                'tags': ['governance', 'board', 'compensation', 'shareholders']
            },
            {
                'title': f'{company_name} Improves Labor Practices and Employee Benefits',
                'description': f'Company announces comprehensive improvements to workplace conditions and employee welfare programs.',
                'content': f'{company_name} has unveiled significant improvements to its labor practices, including enhanced benefits packages, flexible work arrangements, and strengthened diversity and inclusion initiatives. The changes come after extensive consultation with employee representatives and labor organizations. CEO stated that investing in human capital is essential for long-term success.',
                'source': 'Workplace Today',
                'author': 'Emily Rodriguez',
                'published_at': datetime.utcnow() - timedelta(days=3),
                'url': f'https://example.com/{company_name.lower()}-labor',
                'image_url': None,
                'company_name': company_name,
                'tags': ['social', 'labor', 'employees', 'diversity']
            },
            {
                'title': f'{company_name} Reports Progress on Climate Goals',
                'description': f'Annual sustainability report shows significant progress in reducing greenhouse gas emissions.',
                'content': f'{company_name} released its annual sustainability report, highlighting substantial progress toward its climate goals. The company reported a 25% reduction in Scope 1 and 2 emissions compared to the previous year. Investments in energy efficiency and renewable energy sources have been key drivers of this progress. Environmental groups have praised the company\'s transparency and commitment.',
                'source': 'Environmental News Network',
                'author': 'David Green',
                'published_at': datetime.utcnow() - timedelta(days=4),
                'url': f'https://example.com/{company_name.lower()}-climate',
                'image_url': None,
                'company_name': company_name,
                'tags': ['climate', 'emissions', 'environmental', 'renewable']
            },
            {
                'title': f'{company_name} Strengthens Supply Chain Ethics Policies',
                'description': f'New comprehensive supplier code of conduct emphasizes human rights and environmental standards.',
                'content': f'{company_name} has implemented a strengthened supplier code of conduct that emphasizes human rights protection, environmental standards, and ethical business practices throughout its supply chain. The new requirements will apply to all suppliers and include regular audits and compliance monitoring. This move represents a significant step in the company\'s social responsibility commitments.',
                'source': 'Supply Chain Management',
                'author': 'Lisa Wang',
                'published_at': datetime.utcnow() - timedelta(days=5),
                'url': f'https://example.com/{company_name.lower()}-supply-chain',
                'image_url': None,
                'company_name': company_name,
                'tags': ['social', 'supply chain', 'human rights', 'ethics']
            }
        ]
        
        return demo_articles

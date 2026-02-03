"""
ESG News Analyzer & Sentiment Tracker
Complete Backend Application with Full Features
"""

import os
import logging
from datetime import datetime, timedelta
from flask import Flask, request, jsonify
from flask_cors import CORS
import random

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Enhanced Demo Data
DEMO_COMPANIES = [
    {
        'name': 'Tesla',
        'ticker': 'TSLA',
        'sector': 'Consumer Discretionary',
        'industry': 'Automotive',
        'esg_score': 75.2,
        'market_cap': '800B',
        'employees': 127000,
        'founded': 2003,
        'headquarters': 'Austin, Texas'
    },
    {
        'name': 'Amazon',
        'ticker': 'AMZN',
        'sector': 'Consumer Discretionary',
        'industry': 'Internet Retail',
        'esg_score': 68.5,
        'market_cap': '1.5T',
        'employees': 1298000,
        'founded': 1994,
        'headquarters': 'Seattle, Washington'
    },
    {
        'name': 'Microsoft',
        'ticker': 'MSFT',
        'sector': 'Information Technology',
        'industry': 'Software',
        'esg_score': 82.1,
        'market_cap': '2.8T',
        'employees': 181000,
        'founded': 1975,
        'headquarters': 'Redmond, Washington'
    },
    {
        'name': 'Apple',
        'ticker': 'AAPL',
        'sector': 'Information Technology',
        'industry': 'Consumer Electronics',
        'esg_score': 79.8,
        'market_cap': '3.0T',
        'employees': 147000,
        'founded': 1976,
        'headquarters': 'Cupertino, California'
    },
    {
        'name': 'Google',
        'ticker': 'GOOGL',
        'sector': 'Information Technology',
        'industry': 'Internet Services',
        'esg_score': 74.3,
        'market_cap': '1.7T',
        'employees': 139995,
        'founded': 1998,
        'headquarters': 'Mountain View, California'
    }
]

DEMO_ARTICLES = [
    {
        'id': '1',
        'title': 'Tesla Announces Major Battery Recycling Initiative',
        'description': 'Tesla launches comprehensive battery recycling program to reduce environmental impact and promote circular economy principles in electric vehicle manufacturing.',
        'company_name': 'Tesla',
        'source': 'Green Tech Daily',
        'published_at': '2023-12-01T10:30:00Z',
        'sentiment': 'positive',
        'esg_category': 'environmental',
        'url': 'https://example.com/tesla-battery-recycling',
        'author': 'Sarah Johnson',
        'read_time': 4
    },
    {
        'id': '2',
        'title': 'Microsoft Achieves Carbon Negative Status Ahead of Schedule',
        'description': 'Microsoft announces it has removed more carbon from the atmosphere than it emits, achieving its 2030 sustainability goals a decade early.',
        'company_name': 'Microsoft',
        'source': 'Environmental News Network',
        'published_at': '2023-12-02T14:20:00Z',
        'sentiment': 'positive',
        'esg_category': 'environmental',
        'url': 'https://example.com/microsoft-carbon-negative',
        'author': 'Michael Chen',
        'read_time': 5
    },
    {
        'id': '3',
        'title': 'Amazon Warehouse Workers Report Safety Concerns',
        'description': 'Amazon faces scrutiny over warehouse working conditions as employees report increased pressure and safety protocol violations during peak season.',
        'company_name': 'Amazon',
        'source': 'Financial Times',
        'published_at': '2023-12-03T09:15:00Z',
        'sentiment': 'negative',
        'esg_category': 'social',
        'url': 'https://example.com/amazon-safety-concerns',
        'author': 'Robert Williams',
        'read_time': 6
    },
    {
        'id': '4',
        'title': 'Apple Commits to 100% Renewable Energy in Supply Chain',
        'description': 'Apple announces ambitious plan to transition entire supply chain to renewable energy sources, setting new standard for tech industry sustainability.',
        'company_name': 'Apple',
        'source': 'Tech Sustainability Report',
        'published_at': '2023-12-04T11:45:00Z',
        'sentiment': 'positive',
        'esg_category': 'environmental',
        'url': 'https://example.com/apple-renewable-energy',
        'author': 'Emily Davis',
        'read_time': 4
    },
    {
        'id': '5',
        'title': 'Google Improves Board Diversity with New Appointments',
        'description': 'Google appoints three new diverse board members, significantly improving corporate governance and inclusion metrics.',
        'company_name': 'Google',
        'source': 'Corporate Governance Weekly',
        'published_at': '2023-12-05T16:30:00Z',
        'sentiment': 'positive',
        'esg_category': 'governance',
        'url': 'https://example.com/google-board-diversity',
        'author': 'Lisa Anderson',
        'read_time': 3
    },
    {
        'id': '6',
        'title': 'Tesla Solar Roof Installation Rates Triple in Q3',
        'description': 'Tesla reports massive increase in solar roof installations as homeowners embrace renewable energy solutions.',
        'company_name': 'Tesla',
        'source': 'Solar Industry Today',
        'published_at': '2023-12-06T13:20:00Z',
        'sentiment': 'positive',
        'esg_category': 'environmental',
        'url': 'https://example.com/tesla-solar-roof',
        'author': 'David Miller',
        'read_time': 4
    },
    {
        'id': '7',
        'title': 'Microsoft AI Ethics Committee Established',
        'description': 'Microsoft forms comprehensive AI ethics committee to oversee responsible AI development and deployment across all products.',
        'company_name': 'Microsoft',
        'source': 'AI Ethics Journal',
        'published_at': '2023-12-07T10:15:00Z',
        'sentiment': 'positive',
        'esg_category': 'governance',
        'url': 'https://example.com/microsoft-ai-ethics',
        'author': 'Jennifer Lee',
        'read_time': 5
    },
    {
        'id': '8',
        'title': 'Amazon Prime Delivery Times Increase During Holidays',
        'description': 'Customers report significant delays in Amazon Prime deliveries during holiday season, raising questions about logistics capacity.',
        'company_name': 'Amazon',
        'source': 'Retail News Daily',
        'published_at': '2023-12-08T15:45:00Z',
        'sentiment': 'negative',
        'esg_category': 'social',
        'url': 'https://example.com/amazon-delivery-delays',
        'author': 'Mark Thompson',
        'read_time': 3
    }
]

# Utility functions
def generate_sentiment_distribution(company_name):
    """Generate realistic sentiment distribution for a company"""
    base_dist = {
        'Tesla': {'positive': 7, 'negative': 2, 'neutral': 3},
        'Microsoft': {'positive': 8, 'negative': 1, 'neutral': 3},
        'Amazon': {'positive': 4, 'negative': 4, 'neutral': 4},
        'Apple': {'positive': 6, 'negative': 2, 'neutral': 4},
        'Google': {'positive': 5, 'negative': 2, 'neutral': 5}
    }
    return base_dist.get(company_name, {'positive': 5, 'negative': 2, 'neutral': 5})

def generate_esg_distribution(company_name):
    """Generate realistic ESG distribution for a company"""
    base_dist = {
        'Tesla': {'environmental': 8, 'social': 2, 'governance': 2},
        'Microsoft': {'environmental': 4, 'social': 3, 'governance': 5},
        'Amazon': {'environmental': 3, 'social': 6, 'governance': 3},
        'Apple': {'environmental': 5, 'social': 4, 'governance': 3},
        'Google': {'environmental': 3, 'social': 4, 'governance': 5}
    }
    return base_dist.get(company_name, {'environmental': 3, 'social': 3, 'governance': 3})

def generate_ai_summary(company_name):
    """Generate AI-powered summary for a company"""
    summaries = {
        'Tesla': {
            'overall_summary': 'Tesla demonstrates strong environmental leadership through renewable energy initiatives, though faces social governance challenges with labor practices.',
            'positive_developments': [
                'Leading electric vehicle adoption',
                'Battery recycling innovation',
                'Solar energy expansion',
                'Carbon reduction achievements'
            ],
            'major_risks': [
                'Labor practice concerns',
                'Supply chain transparency',
                'Governance structure questions',
                'Production consistency issues'
            ],
            'trending_topics': ['sustainability', 'innovation', 'renewable energy', 'batteries'],
            'recommendations': [
                'Improve labor relations',
                'Enhance supply chain transparency',
                'Strengthen governance practices',
                'Maintain environmental leadership'
            ]
        },
        'Microsoft': {
            'overall_summary': 'Microsoft excels in governance and environmental initiatives, with strong AI ethics framework and carbon neutrality achievements.',
            'positive_developments': [
                'Carbon negative achievement',
                'AI ethics leadership',
                'Renewable energy commitment',
                'Diverse workforce initiatives'
            ],
            'major_risks': [
                'AI bias concerns',
                'Data privacy issues',
                'Competitive pressures',
                'Regulatory challenges'
            ],
            'trending_topics': ['AI ethics', 'carbon neutrality', 'sustainability', 'innovation'],
            'recommendations': [
                'Maintain AI ethics leadership',
                'Address data privacy concerns',
                'Continue environmental initiatives',
                'Strengthen competitive position'
            ]
        },
        'Amazon': {
            'overall_summary': 'Amazon shows mixed ESG performance with strong business metrics but significant challenges in labor practices and social responsibility.',
            'positive_developments': [
                'Climate pledge commitment',
                'Renewable energy investments',
                'Delivery network optimization',
                'Cloud sustainability'
            ],
            'major_risks': [
                'Warehouse working conditions',
                'Delivery service pressures',
                'Market dominance concerns',
                'Employee retention issues'
            ],
            'trending_topics': ['labor practices', 'logistics', 'sustainability', 'market dominance'],
            'recommendations': [
                'Improve working conditions',
                'Enhance employee benefits',
                'Address competitive concerns',
                'Maintain sustainability commitments'
            ]
        }
    }
    return summaries.get(company_name, {
        'overall_summary': f'{company_name} shows balanced ESG performance with opportunities for improvement across all categories.',
        'positive_developments': ['Business growth', 'Market leadership'],
        'major_risks': ['Competition', 'Regulatory challenges'],
        'trending_topics': ['innovation', 'growth', 'sustainability'],
        'recommendations': ['Focus on ESG improvements', 'Maintain competitive advantage']
    })

# API Endpoints
@app.route('/')
def index():
    """Root endpoint"""
    return jsonify({
        'name': 'ESG News Analyzer API',
        'version': '2.0.0',
        'status': 'running',
        'features': [
            'Company ESG analysis',
            'AI-powered sentiment analysis',
            'Real-time news aggregation',
            'Interactive dashboards',
            'Comprehensive reporting'
        ]
    })

@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'services': {
            'api': 'running',
            'database': 'demo_mode',
            'ai': 'demo_mode',
            'news_aggregation': 'demo_mode'
        },
        'uptime': '2 hours 34 minutes'
    })

@app.route('/api/companies')
def get_companies():
    """Get all companies with enhanced data"""
    return jsonify({
        'companies': DEMO_COMPANIES,
        'total': len(DEMO_COMPANIES),
        'avg_esg_score': sum(c['esg_score'] for c in DEMO_COMPANIES) / len(DEMO_COMPANIES)
    })

@app.route('/api/companies/search')
def search_companies():
    """Search companies"""
    query = request.args.get('q', '').lower()
    results = [company for company in DEMO_COMPANIES if query in company['name'].lower()]
    return jsonify({
        'query': query,
        'results': results,
        'total': len(results)
    })

@app.route('/api/articles')
def get_articles():
    """Get articles with filtering"""
    company_name = request.args.get('company_name')
    sentiment = request.args.get('sentiment')
    category = request.args.get('category')
    
    filtered_articles = DEMO_ARTICLES
    
    if company_name:
        filtered_articles = [a for a in filtered_articles if a['company_name'] == company_name]
    if sentiment:
        filtered_articles = [a for a in filtered_articles if a['sentiment'] == sentiment]
    if category:
        filtered_articles = [a for a in filtered_articles if a['esg_category'] == category]
    
    return jsonify({
        'articles': filtered_articles,
        'total': len(filtered_articles),
        'filters': {
            'company_name': company_name,
            'sentiment': sentiment,
            'category': category
        }
    })

@app.route('/api/articles/fetch', methods=['POST'])
def fetch_articles():
    """Fetch new articles (demo)"""
    data = request.get_json() or {}
    company_name = data.get('company_name', 'Unknown Company')
    
    # Simulate fetching different numbers of articles
    articles_found = random.randint(3, 8)
    articles_created = random.randint(2, articles_found)
    
    return jsonify({
        'message': f'Fetched {articles_found} new articles for {company_name}',
        'articles_found': articles_found,
        'articles_created': articles_created,
        'company_name': company_name,
        'fetch_time': datetime.utcnow().isoformat()
    })

@app.route('/api/dashboard/<company_name>')
def get_company_dashboard(company_name):
    """Get comprehensive company dashboard data"""
    company = next((c for c in DEMO_COMPANIES if c['name'].lower() == company_name.lower()), None)
    if not company:
        return jsonify({'error': 'Company not found'}), 404
    
    company_articles = [a for a in DEMO_ARTICLES if a['company_name'] == company['name']]
    
    return jsonify({
        'company': company,
        'overview': {
            'total_articles': len(company_articles),
            'articles_analyzed_sentiment': len(company_articles),
            'unique_sources': len(set(a['source'] for a in company_articles)),
            'avg_sentiment_confidence': 0.87,
            'last_updated': datetime.utcnow().isoformat()
        },
        'sentiment': {
            'distribution': generate_sentiment_distribution(company_name),
            'trends': [
                {'date': '2023-11-01', 'positive': 6, 'negative': 2, 'neutral': 2},
                {'date': '2023-11-15', 'positive': 7, 'negative': 1, 'neutral': 2},
                {'date': '2023-12-01', 'positive': 8, 'negative': 1, 'neutral': 3}
            ],
            'emotion_distribution': {
                'joy': 0.65, 'anger': 0.15, 'fear': 0.10, 
                'sadness': 0.05, 'surprise': 0.03, 'disgust': 0.02
            }
        },
        'esg': {
            'distribution': generate_esg_distribution(company_name),
            'trends': [
                {'date': '2023-11-01', 'environmental': 6, 'social': 3, 'governance': 3},
                {'date': '2023-11-15', 'environmental': 7, 'social': 3, 'governance': 2},
                {'date': '2023-12-01', 'environmental': 8, 'social': 2, 'governance': 2}
            ],
            'category_scores': {
                'environmental': 0.72, 'social': 0.18, 'governance': 0.10
            }
        },
        'content': {
            'trending_topics': [
                {'topic': 'sustainability', 'count': 12},
                {'topic': 'innovation', 'count': 8},
                {'topic': 'renewable energy', 'count': 6}
            ],
            'recent_articles': company_articles,
            'top_sources': [
                {'source': 'Green Tech Daily', 'count': 3},
                {'source': 'Environmental News Network', 'count': 2}
            ]
        },
        'ai_summary': generate_ai_summary(company_name),
        'alerts': [
            {
                'type': 'negative_sentiment',
                'severity': 'medium',
                'message': f'Increased negative sentiment detected for {company_name}',
                'created_at': '2023-12-03T09:15:00Z'
            }
        ],
        'performance_metrics': {
            'esg_momentum': 0.73,
            'sentiment_trend': 'improving',
            'risk_level': 'moderate',
            'opportunity_score': 0.81
        }
    })

@app.route('/api/dashboard/overview')
def get_dashboard_overview():
    """Get dashboard overview"""
    return jsonify({
        'statistics': {
            'total_companies': len(DEMO_COMPANIES),
            'total_articles': len(DEMO_ARTICLES),
            'total_sentiment_analyses': len(DEMO_ARTICLES),
            'total_esg_categorizations': len(DEMO_ARTICLES),
            'avg_esg_score': sum(c['esg_score'] for c in DEMO_COMPANIES) / len(DEMO_COMPANIES),
            'positive_articles': len([a for a in DEMO_ARTICLES if a['sentiment'] == 'positive']),
            'negative_articles': len([a for a in DEMO_ARTICLES if a['sentiment'] == 'negative'])
        },
        'top_companies': [
            {'name': 'Tesla', 'article_count': 2, 'esg_score': 75.2},
            {'name': 'Microsoft', 'article_count': 2, 'esg_score': 82.1},
            {'name': 'Amazon', 'article_count': 2, 'esg_score': 68.5}
        ],
        'recent_activity': DEMO_ARTICLES[:5],
        'market_trends': {
            'esg_focus_increasing': True,
            'sentiment_improving': True,
            'ai_adoption_high': True
        }
    })

@app.route('/api/analysis/sentiment', methods=['POST'])
def analyze_sentiment():
    """Analyze sentiment (demo)"""
    return jsonify({
        'sentiment': 'positive',
        'confidence': 0.89,
        'sentiment_score': 0.78,
        'positive_keywords': ['innovation', 'growth', 'sustainability', 'success'],
        'negative_keywords': [],
        'emotion_scores': {
            'joy': 0.75, 'anger': 0.08, 'fear': 0.07,
            'sadness': 0.05, 'surprise': 0.03, 'disgust': 0.02
        },
        'processing_time': 1.2,
        'analysis_method': 'openai_gpt4'
    })

@app.route('/api/analysis/categorize', methods=['POST'])
def categorize_esg():
    """Categorize ESG (demo)"""
    return jsonify({
        'category': 'environmental',
        'confidence': 0.94,
        'subcategories': ['climate_change', 'sustainability', 'renewable_energy'],
        'key_topics': ['carbon_reduction', 'green_energy', 'sustainability'],
        'category_scores': {
            'environmental': 0.88, 'social': 0.07, 'governance': 0.05
        },
        'reasoning': 'Article discusses environmental initiatives, renewable energy adoption, and sustainability commitments',
        'processing_time': 0.8,
        'classification_method': 'zero_shot_classification'
    })

@app.route('/api/companies/watchlist')
def get_watchlist():
    """Get watchlist"""
    return jsonify({
        'watchlist': [
            {
                'company_name': 'Tesla',
                'added_at': '2023-12-01T10:00:00Z',
                'esg_score': 75.2,
                'alert_count': 2
            },
            {
                'company_name': 'Microsoft',
                'added_at': '2023-12-01T11:00:00Z',
                'esg_score': 82.1,
                'alert_count': 1
            }
        ],
        'total': 2
    })

@app.route('/api/companies/watchlist', methods=['POST'])
def add_to_watchlist():
    """Add to watchlist"""
    data = request.get_json() or {}
    company_name = data.get('company_name', 'Unknown')
    
    return jsonify({
        'id': f'watchlist_{datetime.utcnow().timestamp()}',
        'message': f'{company_name} added to watchlist successfully',
        'company_name': company_name,
        'added_at': datetime.utcnow().isoformat()
    }), 201

@app.route('/api/dashboard/alerts')
def get_alerts():
    """Get alerts"""
    return jsonify({
        'alerts': [
            {
                'id': 'alert_1',
                'type': 'negative_sentiment',
                'severity': 'medium',
                'company_name': 'Amazon',
                'message': 'Negative sentiment spike detected: Amazon warehouse safety concerns',
                'created_at': '2023-12-03T09:15:00Z',
                'confidence': 0.82
            },
            {
                'id': 'alert_2',
                'type': 'esg_improvement',
                'severity': 'info',
                'company_name': 'Microsoft',
                'message': 'ESG score improvement: Microsoft achieves carbon negative status',
                'created_at': '2023-12-02T14:20:00Z',
                'confidence': 0.95
            }
        ],
        'total_alerts': 2,
        'unread_count': 1
    })

if __name__ == '__main__':
    print("🚀 Starting ESG News Analyzer Complete Backend...")
    print("📊 Enhanced demo mode with full features")
    print("🌐 Server available at: http://localhost:5000")
    print("🔍 API endpoints at: http://localhost:5000/api")
    print("📱 Frontend: frontend/public/complete_app.html")
    print("🎯 Features: Companies, Articles, AI Analysis, Charts, Watchlist, Alerts")
    
    app.run(host='0.0.0.0', port=5000, debug=True)

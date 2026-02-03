"""
ESG News Analyzer & Sentiment Tracker
Simple Flask Application for Demo
"""

import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Demo data
DEMO_COMPANIES = [
    {
        'name': 'Tesla',
        'ticker': 'TSLA',
        'sector': 'Consumer Discretionary',
        'industry': 'Automotive',
        'esg_score': 75.2
    },
    {
        'name': 'Amazon',
        'ticker': 'AMZN',
        'sector': 'Consumer Discretionary',
        'industry': 'Internet Retail',
        'esg_score': 68.5
    },
    {
        'name': 'Microsoft',
        'ticker': 'MSFT',
        'sector': 'Information Technology',
        'industry': 'Software',
        'esg_score': 82.1
    }
]

DEMO_ARTICLES = [
    {
        'id': '1',
        'title': 'Tesla Announces New Sustainability Initiative',
        'description': 'Tesla launches comprehensive environmental program to reduce carbon footprint.',
        'company_name': 'Tesla',
        'source': 'Business News Daily',
        'published_at': '2023-12-01T10:30:00Z',
        'sentiment': 'positive',
        'esg_category': 'environmental'
    },
    {
        'id': '2',
        'title': 'Microsoft Reports Progress on Climate Goals',
        'description': 'Microsoft shows significant progress toward its climate goals.',
        'company_name': 'Microsoft',
        'source': 'Environmental News Network',
        'published_at': '2023-12-02T14:20:00Z',
        'sentiment': 'positive',
        'esg_category': 'environmental'
    },
    {
        'id': '3',
        'title': 'Amazon Faces Labor Practice Questions',
        'description': 'Amazon faces scrutiny over warehouse working conditions.',
        'company_name': 'Amazon',
        'source': 'Financial Times',
        'published_at': '2023-12-03T09:15:00Z',
        'sentiment': 'negative',
        'esg_category': 'social'
    }
]

@app.route('/')
def index():
    """Root endpoint"""
    return jsonify({
        'name': 'ESG News Analyzer API',
        'version': '1.0.0',
        'status': 'running',
        'message': 'ESG News Analyzer is running successfully!'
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
            'ai': 'demo_mode'
        }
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

@app.route('/api/companies')
def get_companies():
    """Get all companies"""
    return jsonify({
        'companies': DEMO_COMPANIES,
        'total': len(DEMO_COMPANIES)
    })

@app.route('/api/companies/initialize', methods=['POST'])
def initialize_demo():
    """Initialize demo data"""
    return jsonify({
        'message': 'Demo companies initialized successfully',
        'total_companies': len(DEMO_COMPANIES)
    })

@app.route('/api/articles')
def get_articles():
    """Get articles"""
    company_name = request.args.get('company_name')
    if company_name:
        filtered_articles = [article for article in DEMO_ARTICLES if article['company_name'] == company_name]
    else:
        filtered_articles = DEMO_ARTICLES
    
    return jsonify({
        'articles': filtered_articles,
        'total': len(filtered_articles)
    })

@app.route('/api/articles/fetch', methods=['POST'])
def fetch_articles():
    """Fetch new articles (demo)"""
    data = request.get_json() or {}
    company_name = data.get('company_name', 'Unknown Company')
    
    return jsonify({
        'message': f'Fetched 5 new articles for {company_name}',
        'articles_found': 5,
        'articles_created': 5,
        'company_name': company_name
    })

@app.route('/api/analysis/sentiment', methods=['POST'])
def analyze_sentiment():
    """Analyze sentiment (demo)"""
    return jsonify({
        'sentiment': 'positive',
        'confidence': 0.85,
        'sentiment_score': 0.75,
        'positive_keywords': ['growth', 'success', 'innovation'],
        'negative_keywords': [],
        'emotion_scores': {'joy': 0.8, 'anger': 0.1},
        'analysis_method': 'demo'
    })

@app.route('/api/analysis/categorize', methods=['POST'])
def categorize_esg():
    """Categorize ESG (demo)"""
    return jsonify({
        'category': 'environmental',
        'confidence': 0.92,
        'subcategories': ['climate_change', 'sustainability'],
        'key_topics': ['renewable_energy', 'carbon_reduction'],
        'category_scores': {'environmental': 0.9, 'social': 0.05, 'governance': 0.05},
        'reasoning': 'Article discusses environmental initiatives and sustainability',
        'classification_method': 'demo'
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
            'avg_esg_score': sum(c['esg_score'] for c in DEMO_COMPANIES) / len(DEMO_COMPANIES)
        },
        'top_companies': [
            {'name': 'Tesla', 'article_count': 1},
            {'name': 'Microsoft', 'article_count': 1},
            {'name': 'Amazon', 'article_count': 1}
        ],
        'recent_activity': DEMO_ARTICLES
    })

@app.route('/api/dashboard/<company_name>')
def get_company_dashboard(company_name):
    """Get company dashboard data"""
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
            'avg_sentiment_confidence': 0.85
        },
        'sentiment': {
            'distribution': {'positive': 2, 'negative': 1, 'neutral': 0},
            'trends': [],
            'emotion_distribution': {'joy': 0.7, 'anger': 0.2, 'fear': 0.1}
        },
        'esg': {
            'distribution': {'environmental': 2, 'social': 1, 'governance': 0},
            'trends': [],
            'category_scores': {'environmental': 0.7, 'social': 0.3, 'governance': 0.0}
        },
        'content': {
            'trending_topics': [{'topic': 'sustainability', 'count': 2}],
            'recent_articles': company_articles
        },
        'ai_summary': {
            'overall_summary': f'{company_name} shows strong ESG performance with positive environmental initiatives.',
            'positive_developments': ['Renewable energy investments', 'Sustainability programs'],
            'major_risks': ['Limited governance disclosure', 'Supply chain concerns'],
            'trending_topics': ['sustainability', 'climate', 'innovation'],
            'recommendations': ['Improve transparency', 'Enhance governance reporting']
        }
    })

@app.route('/api/companies/watchlist')
def get_watchlist():
    """Get watchlist"""
    return jsonify({
        'watchlist': [
            {'company_name': 'Tesla', 'added_at': '2023-12-01T10:00:00Z'},
            {'company_name': 'Microsoft', 'added_at': '2023-12-01T11:00:00Z'}
        ]
    })

@app.route('/api/companies/watchlist', methods=['POST'])
def add_to_watchlist():
    """Add to watchlist"""
    data = request.get_json() or {}
    company_name = data.get('company_name', 'Unknown')
    
    return jsonify({
        'id': 'watchlist_123',
        'message': f'{company_name} added to watchlist'
    }), 201

@app.route('/api/dashboard/alerts')
def get_alerts():
    """Get alerts"""
    return jsonify({
        'alerts': [
            {
                'type': 'negative_sentiment',
                'severity': 'medium',
                'company_name': 'Amazon',
                'message': 'Negative sentiment detected: Amazon faces labor practice questions',
                'created_at': '2023-12-03T09:15:00Z'
            }
        ],
        'total_alerts': 1
    })

if __name__ == '__main__':
    print("🚀 Starting ESG News Analyzer Backend...")
    print("📊 Demo mode - Using sample data")
    print("🌐 Server will be available at: http://localhost:5000")
    print("🔍 API endpoints available at: http://localhost:5000/api")
    
    app.run(host='0.0.0.0', port=5000, debug=True)

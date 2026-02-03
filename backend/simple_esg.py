"""
ESG News Analyzer - Simple Working Version
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import random
from datetime import datetime

app = Flask(__name__)
CORS(app)

# Sample Companies
COMPANIES = [
    {'id': 1, 'name': 'Tesla', 'industry': 'Automotive', 'esg_score': 75.2},
    {'id': 2, 'name': 'Amazon', 'industry': 'E-commerce', 'esg_score': 68.5},
    {'id': 3, 'name': 'Microsoft', 'industry': 'Software', 'esg_score': 82.1},
    {'id': 4, 'name': 'BP', 'industry': 'Oil & Gas', 'esg_score': 62.3},
    {'id': 5, 'name': 'Unilever', 'industry': 'Consumer Goods', 'esg_score': 78.9}
]

# Sample Articles
ARTICLES = [
    {
        'id': 1,
        'company_id': 1,
        'company_name': 'Tesla',
        'title': 'Tesla Accelerates Battery Recycling Program',
        'content': 'Tesla announced expansion of battery recycling initiatives.',
        'source': 'Environmental News',
        'published_date': '2024-01-15T10:30:00Z',
        'sentiment': 'positive',
        'sentiment_score': 0.85,
        'esg_category': 'environmental',
        'key_topics': ['battery recycling', 'sustainability']
    },
    {
        'id': 2,
        'company_id': 1,
        'company_name': 'Tesla',
        'title': 'Tesla Faces Labor Union Organizing Efforts',
        'content': 'Tesla workers are organizing for union representation.',
        'source': 'Labor News',
        'published_date': '2024-01-10T15:45:00Z',
        'sentiment': 'negative',
        'sentiment_score': -0.68,
        'esg_category': 'social',
        'key_topics': ['labor unions', 'worker rights']
    },
    {
        'id': 3,
        'company_id': 2,
        'company_name': 'Amazon',
        'title': 'Amazon Warehouse Workers Report Safety Concerns',
        'content': 'Amazon warehouse workers report safety concerns during peak season.',
        'source': 'Labor Rights Watch',
        'published_date': '2024-01-10T09:15:00Z',
        'sentiment': 'negative',
        'sentiment_score': -0.72,
        'esg_category': 'social',
        'key_topics': ['labor practices', 'worker safety']
    },
    {
        'id': 4,
        'company_id': 2,
        'company_name': 'Amazon',
        'title': 'Amazon Commits $10 Billion to Housing Initiative',
        'content': 'Amazon announced $10 billion commitment for affordable housing.',
        'source': 'Community News',
        'published_date': '2024-01-08T16:45:00Z',
        'sentiment': 'positive',
        'sentiment_score': 0.81,
        'esg_category': 'social',
        'key_topics': ['affordable housing', 'community investment']
    },
    {
        'id': 5,
        'company_id': 3,
        'company_name': 'Microsoft',
        'title': 'Microsoft Achieves Carbon Negative Status',
        'content': 'Microsoft achieved carbon negative status ahead of schedule.',
        'source': 'Climate Action Daily',
        'published_date': '2024-01-14T11:30:00Z',
        'sentiment': 'positive',
        'sentiment_score': 0.92,
        'esg_category': 'environmental',
        'key_topics': ['carbon negative', 'climate change']
    },
    {
        'id': 6,
        'company_id': 3,
        'company_name': 'Microsoft',
        'title': 'Microsoft Establishes AI Ethics Committee',
        'content': 'Microsoft formed AI ethics committee for responsible AI development.',
        'source': 'AI Ethics Journal',
        'published_date': '2024-01-11T13:20:00Z',
        'sentiment': 'positive',
        'sentiment_score': 0.75,
        'esg_category': 'governance',
        'key_topics': ['AI ethics', 'corporate governance']
    },
    {
        'id': 7,
        'company_id': 4,
        'company_name': 'BP',
        'title': 'BP Accelerates Renewable Energy Investments',
        'content': 'BP announced $40 billion for low-carbon projects by 2030.',
        'source': 'Energy News',
        'published_date': '2024-01-13T15:30:00Z',
        'sentiment': 'positive',
        'sentiment_score': 0.79,
        'esg_category': 'environmental',
        'key_topics': ['renewable energy', 'energy transition']
    },
    {
        'id': 8,
        'company_id': 4,
        'company_name': 'BP',
        'title': 'BP Faces Shareholder Pressure Over Climate Disclosure',
        'content': 'BP faces pressure from shareholders for better climate disclosure.',
        'source': 'Shareholder News',
        'published_date': '2024-01-09T10:45:00Z',
        'sentiment': 'negative',
        'sentiment_score': -0.65,
        'esg_category': 'governance',
        'key_topics': ['shareholder rights', 'climate disclosure']
    },
    {
        'id': 9,
        'company_id': 5,
        'company_name': 'Unilever',
        'title': 'Unilever Launches Sustainable Living Plan',
        'content': 'Unilever unveiled Sustainable Living Plan with ambitious 2030 goals.',
        'source': 'Sustainability News',
        'published_date': '2024-01-16T12:15:00Z',
        'sentiment': 'positive',
        'sentiment_score': 0.88,
        'esg_category': 'environmental',
        'key_topics': ['sustainability', 'environmental impact']
    },
    {
        'id': 10,
        'company_id': 5,
        'company_name': 'Unilever',
        'title': 'Unilever Improves Supply Chain Labor Standards',
        'content': 'Unilever improved supply chain labor standards after audits.',
        'source': 'Supply Chain News',
        'published_date': '2024-01-12T14:45:00Z',
        'sentiment': 'positive',
        'sentiment_score': 0.76,
        'esg_category': 'social',
        'key_topics': ['supply chain', 'labor standards']
    }
]

def get_sentiment_distribution(company_name):
    company_articles = [a for a in ARTICLES if a['company_name'] == company_name]
    positive = len([a for a in company_articles if a['sentiment'] == 'positive'])
    negative = len([a for a in company_articles if a['sentiment'] == 'negative'])
    neutral = len([a for a in company_articles if a['sentiment'] == 'neutral'])
    
    return {
        'positive': positive,
        'negative': negative,
        'neutral': neutral,
        'total': len(company_articles)
    }

def get_esg_distribution(company_name):
    company_articles = [a for a in ARTICLES if a['company_name'] == company_name]
    environmental = len([a for a in company_articles if a['esg_category'] == 'environmental'])
    social = len([a for a in company_articles if a['esg_category'] == 'social'])
    governance = len([a for a in company_articles if a['esg_category'] == 'governance'])
    
    return {
        'environmental': environmental,
        'social': social,
        'governance': governance,
        'total': len(company_articles)
    }

def generate_ai_summary(company_name):
    company_articles = [a for a in ARTICLES if a['company_name'] == company_name]
    sentiment_dist = get_sentiment_distribution(company_name)
    esg_dist = get_esg_distribution(company_name)
    
    positive_aspects = [a['title'] for a in company_articles if a['sentiment'] == 'positive']
    concerns = [a['title'] for a in company_articles if a['sentiment'] == 'negative']
    
    return {
        'overall_summary': f'{company_name} shows mixed ESG performance with {sentiment_dist["positive"]} positive developments and {sentiment_dist["negative"]} areas of concern.',
        'positive_developments': positive_aspects[:3],
        'major_concerns': concerns[:3],
        'trending_topics': list(set([topic for article in company_articles for topic in article['key_topics']]))[:5],
        'recommendations': [
            'Continue monitoring ESG performance metrics',
            'Address identified concerns proactively',
            'Enhance transparency in ESG reporting'
        ]
    }

# API Routes
@app.route('/')
def index():
    return jsonify({
        'name': 'ESG News Analyzer API',
        'version': '1.0.0',
        'features': ['Company search', 'AI sentiment analysis', 'ESG categorization', 'Dashboard']
    })

@app.route('/api/health')
def health_check():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.utcnow().isoformat(),
        'services': {'api': 'running', 'ai_analysis': 'simulated'}
    })

@app.route('/api/companies')
def get_companies():
    return jsonify({
        'companies': COMPANIES,
        'total': len(COMPANIES)
    })

@app.route('/api/companies/search')
def search_companies():
    query = request.args.get('q', '').lower()
    results = [company for company in COMPANIES if query in company['name'].lower()]
    return jsonify({
        'query': query,
        'results': results,
        'total': len(results)
    })

@app.route('/api/articles')
def get_articles():
    company_name = request.args.get('company_name')
    sentiment = request.args.get('sentiment')
    esg_category = request.args.get('esg_category')
    
    filtered_articles = ARTICLES.copy()
    
    if company_name:
        filtered_articles = [a for a in filtered_articles if a['company_name'].lower() == company_name.lower()]
    if sentiment:
        filtered_articles = [a for a in filtered_articles if a['sentiment'] == sentiment]
    if esg_category:
        filtered_articles = [a for a in filtered_articles if a['esg_category'] == esg_category]
    
    return jsonify({
        'articles': filtered_articles,
        'total': len(filtered_articles)
    })

@app.route('/api/analysis/sentiment', methods=['POST'])
def analyze_sentiment():
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'error': 'Text is required'}), 400
    
    text = data['text'].lower()
    positive_keywords = ['good', 'great', 'positive', 'success', 'sustainability', 'renewable']
    negative_keywords = ['bad', 'negative', 'concern', 'problem', 'pollution']
    
    positive_count = sum(1 for word in positive_keywords if word in text)
    negative_count = sum(1 for word in negative_keywords if word in text)
    
    if positive_count > negative_count:
        sentiment = 'positive'
        score = random.uniform(0.6, 0.9)
    elif negative_count > positive_count:
        sentiment = 'negative'
        score = random.uniform(-0.9, -0.6)
    else:
        sentiment = 'neutral'
        score = random.uniform(-0.3, 0.3)
    
    return jsonify({
        'sentiment': sentiment,
        'sentiment_score': score,
        'confidence': random.uniform(0.85, 0.95)
    })

@app.route('/api/analysis/categorize', methods=['POST'])
def categorize_esg():
    data = request.get_json()
    if not data or 'text' not in data:
        return jsonify({'error': 'Text is required'}), 400
    
    text = data['text'].lower()
    environmental_keywords = ['environment', 'climate', 'carbon', 'renewable', 'sustainability']
    social_keywords = ['labor', 'employee', 'community', 'diversity', 'safety']
    governance_keywords = ['board', 'ethics', 'transparency', 'shareholder', 'governance']
    
    env_count = sum(1 for word in environmental_keywords if word in text)
    soc_count = sum(1 for word in social_keywords if word in text)
    gov_count = sum(1 for word in governance_keywords if word in text)
    
    if env_count >= soc_count and env_count >= gov_count:
        category = 'environmental'
    elif soc_count >= gov_count:
        category = 'social'
    else:
        category = 'governance'
    
    return jsonify({
        'category': category,
        'confidence': random.uniform(0.75, 0.95)
    })

@app.route('/api/dashboard/<company_name>')
def get_company_dashboard(company_name):
    company = next((c for c in COMPANIES if c['name'].lower() == company_name.lower()), None)
    if not company:
        return jsonify({'error': 'Company not found'}), 404
    
    company_articles = [a for a in ARTICLES if a['company_name'] == company['name']]
    
    return jsonify({
        'company': company,
        'overview': {
            'total_articles': len(company_articles),
            'unique_sources': len(set(a['source'] for a in company_articles))
        },
        'sentiment_analysis': {
            'distribution': get_sentiment_distribution(company_name)
        },
        'esg_analysis': {
            'distribution': get_esg_distribution(company_name)
        },
        'ai_summary': generate_ai_summary(company_name),
        'recent_articles': company_articles[:5]
    })

@app.route('/api/dashboard/overview')
def get_dashboard_overview():
    return jsonify({
        'statistics': {
            'total_companies': len(COMPANIES),
            'total_articles': len(ARTICLES),
            'average_esg_score': sum(c['esg_score'] for c in COMPANIES) / len(COMPANIES)
        },
        'sentiment_overview': {
            'total_positive': len([a for a in ARTICLES if a['sentiment'] == 'positive']),
            'total_negative': len([a for a in ARTICLES if a['sentiment'] == 'negative'])
        },
        'esg_overview': {
            'total_environmental': len([a for a in ARTICLES if a['esg_category'] == 'environmental']),
            'total_social': len([a for a in ARTICLES if a['esg_category'] == 'social']),
            'total_governance': len([a for a in ARTICLES if a['esg_category'] == 'governance'])
        }
    })

@app.route('/api/alerts')
def get_alerts():
    negative_articles = [a for a in ARTICLES if a['sentiment'] == 'negative']
    
    alerts = []
    for article in negative_articles:
        alerts.append({
            'id': f"alert_{article['id']}",
            'company_name': article['company_name'],
            'title': article['title'],
            'message': f"Negative sentiment detected: {article['title']}",
            'timestamp': article['published_date']
        })
    
    return jsonify({
        'alerts': alerts,
        'total': len(alerts)
    })

@app.route('/api/watchlist')
def get_watchlist():
    return jsonify({
        'watchlist': [
            {'company_id': 1, 'company_name': 'Tesla', 'esg_score': 75.2},
            {'company_id': 3, 'company_name': 'Microsoft', 'esg_score': 82.1}
        ],
        'total': 2
    })

if __name__ == '__main__':
    print("🌍 ESG News Analyzer - Working Version")
    print("✅ Features: Company Search, AI Sentiment Analysis, ESG Categorization")
    print("📊 Dashboard: Charts, AI Summaries")
    print("🚀 Starting on http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)

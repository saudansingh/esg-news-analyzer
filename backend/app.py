"""
ESG News Analyzer & Sentiment Tracker
Main Flask Application
"""

import os
import logging
from datetime import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from pymongo import MongoClient
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
app.config['JWT_SECRET_KEY'] = os.getenv('SECRET_KEY', 'jwt-secret-key')
app.config['MONGODB_URI'] = os.getenv('MONGODB_URI', 'mongodb://localhost:27017/esg_analyzer')

# Initialize extensions
CORS(app)
jwt = JWTManager(app)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s %(levelname)s %(name)s %(message)s',
    handlers=[
        logging.FileHandler('esg_analyzer.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Database connection
try:
    client = MongoClient(app.config['MONGODB_URI'])
    db = client.esg_analyzer
    logger.info("Connected to MongoDB successfully")
except Exception as e:
    logger.error(f"Failed to connect to MongoDB: {e}")
    db = None

# Import routes after app initialization
from routes.companies import companies_bp
from routes.articles import articles_bp
from routes.analysis import analysis_bp
from routes.dashboard import dashboard_bp

# Register blueprints
app.register_blueprint(companies_bp, url_prefix='/api/companies')
app.register_blueprint(articles_bp, url_prefix='/api/articles')
app.register_blueprint(analysis_bp, url_prefix='/api/analysis')
app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')

# Health check endpoint
@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    try:
        # Check database connection
        db_status = "connected" if db else "disconnected"
        
        # Check API keys
        openai_key = bool(os.getenv('OPENAI_API_KEY'))
        news_key = bool(os.getenv('NEWS_API_KEY') or os.getenv('GNEWS_API_KEY'))
        
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.utcnow().isoformat(),
            'database': db_status,
            'apis': {
                'openai': 'configured' if openai_key else 'missing',
                'news': 'configured' if news_key else 'missing'
            }
        }), 200
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return jsonify({
            'status': 'unhealthy',
            'error': str(e),
            'timestamp': datetime.utcnow().isoformat()
        }), 500

# Root endpoint
@app.route('/')
def index():
    """Root endpoint with API information"""
    return jsonify({
        'name': 'ESG News Analyzer API',
        'version': '1.0.0',
        'description': 'AI-powered ESG news analysis and sentiment tracking',
        'endpoints': {
            'health': '/api/health',
            'companies': '/api/companies',
            'articles': '/api/articles',
            'analysis': '/api/analysis',
            'dashboard': '/api/dashboard'
        },
        'documentation': '/api/docs'
    })

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    logger.error(f"Internal server error: {error}")
    return jsonify({'error': 'Internal server error'}), 500

@app.errorhandler(400)
def bad_request(error):
    return jsonify({'error': 'Bad request'}), 400

# JWT error handlers
@jwt.expired_token_loader
def expired_token_callback(jwt_header, jwt_payload):
    return jsonify({'error': 'Token has expired'}), 401

@jwt.invalid_token_loader
def invalid_token_callback(error):
    return jsonify({'error': 'Invalid token'}), 401

@jwt.unauthorized_loader
def missing_token_callback(error):
    return jsonify({'error': 'Authorization token is required'}), 401

# Initialize database collections and indexes
def init_database():
    """Initialize database collections and indexes"""
    if not db:
        return
    
    try:
        # Create collections if they don't exist
        collections = ['companies', 'articles', 'sentiment_analysis', 'esg_categories', 'watchlist']
        
        for collection_name in collections:
            if collection_name not in db.list_collection_names():
                db.create_collection(collection_name)
                logger.info(f"Created collection: {collection_name}")
        
        # Create indexes for better performance
        db.articles.create_index([('company_name', 1), ('published_at', -1)])
        db.articles.create_index([('source', 1), ('published_at', -1)])
        db.sentiment_analysis.create_index([('article_id', 1)])
        db.esg_categories.create_index([('article_id', 1)])
        db.watchlist.create_index([('company_name', 1)], unique=True)
        
        logger.info("Database indexes created successfully")
        
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")

# Application startup
def create_app():
    """Application factory pattern"""
    init_database()
    return app

if __name__ == '__main__':
    # Initialize database
    init_database()
    
    # Run the application
    port = int(os.getenv('API_PORT', 5000))
    host = os.getenv('API_HOST', '0.0.0.0')
    debug = os.getenv('FLASK_DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Starting ESG Analyzer API on {host}:{port}")
    app.run(host=host, port=port, debug=debug)

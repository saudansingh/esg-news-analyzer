"""
Companies API Routes
Handles company-related endpoints
"""

from flask import Blueprint, request, jsonify
from datetime import datetime
import logging

from models.company import Company, CompanyModel, DEMO_COMPANIES
from models.article import ArticleModel
from services.news_service import NewsService

logger = logging.getLogger(__name__)

companies_bp = Blueprint('companies', __name__)


@companies_bp.route('/search', methods=['GET'])
def search_companies():
    """Search companies by name or ticker"""
    try:
        query = request.args.get('q', '').strip()
        limit = int(request.args.get('limit', 10))
        
        if not query:
            return jsonify({'error': 'Search query is required'}), 400
        
        # Get database connection
        from app import db
        company_model = CompanyModel(db)
        
        # Search companies
        companies = company_model.search(query, limit)
        
        # Convert to JSON
        results = []
        for company in companies:
            results.append({
                'id': str(company._id) if hasattr(company, '_id') else None,
                'name': company.name,
                'ticker': company.ticker,
                'sector': company.sector,
                'industry': company.industry,
                'country': company.country,
                'esg_score': company.esg_score
            })
        
        return jsonify({
            'query': query,
            'results': results,
            'total': len(results)
        }), 200
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error searching companies: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/', methods=['GET'])
def get_companies():
    """Get all companies with pagination"""
    try:
        limit = int(request.args.get('limit', 50))
        skip = int(request.args.get('skip', 0))
        
        # Get database connection
        from app import db
        company_model = CompanyModel(db)
        
        # Get companies
        companies = company_model.get_all(limit, skip)
        
        # Convert to JSON
        results = []
        for company in companies:
            results.append({
                'id': str(company._id) if hasattr(company, '_id') else None,
                'name': company.name,
                'ticker': company.ticker,
                'sector': company.sector,
                'industry': company.industry,
                'country': company.country,
                'website': company.website,
                'founded_year': company.founded_year,
                'employee_count': company.employee_count,
                'market_cap': company.market_cap,
                'esg_score': company.esg_score,
                'created_at': company.created_at.isoformat() if company.created_at else None,
                'updated_at': company.updated_at.isoformat() if company.updated_at else None
            })
        
        return jsonify({
            'companies': results,
            'pagination': {
                'limit': limit,
                'skip': skip,
                'total': len(results)
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting companies: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/<company_id>', methods=['GET'])
def get_company(company_id):
    """Get company by ID"""
    try:
        # Get database connection
        from app import db
        company_model = CompanyModel(db)
        
        # Get company
        company = company_model.get_by_id(company_id)
        
        if not company:
            return jsonify({'error': 'Company not found'}), 404
        
        return jsonify({
            'id': str(company._id) if hasattr(company, '_id') else None,
            'name': company.name,
            'ticker': company.ticker,
            'sector': company.sector,
            'industry': company.industry,
            'description': company.description,
            'country': company.country,
            'website': company.website,
            'founded_year': company.founded_year,
            'employee_count': company.employee_count,
            'market_cap': company.market_cap,
            'esg_score': company.esg_score,
            'created_at': company.created_at.isoformat() if company.created_at else None,
            'updated_at': company.updated_at.isoformat() if company.updated_at else None
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting company: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/name/<company_name>', methods=['GET'])
def get_company_by_name(company_name):
    """Get company by name"""
    try:
        # Get database connection
        from app import db
        company_model = CompanyModel(db)
        
        # Get company
        company = company_model.get_by_name(company_name)
        
        if not company:
            return jsonify({'error': 'Company not found'}), 404
        
        return jsonify({
            'id': str(company._id) if hasattr(company, '_id') else None,
            'name': company.name,
            'ticker': company.ticker,
            'sector': company.sector,
            'industry': company.industry,
            'description': company.description,
            'country': company.country,
            'website': company.website,
            'founded_year': company.founded_year,
            'employee_count': company.employee_count,
            'market_cap': company.market_cap,
            'esg_score': company.esg_score,
            'created_at': company.created_at.isoformat() if company.created_at else None,
            'updated_at': company.updated_at.isoformat() if company.updated_at else None
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting company by name: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/', methods=['POST'])
def create_company():
    """Create a new company"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        # Validate required fields
        if not data.get('name'):
            return jsonify({'error': 'Company name is required'}), 400
        
        # Create company object
        company = Company(
            name=data['name'],
            ticker=data.get('ticker'),
            sector=data.get('sector'),
            industry=data.get('industry'),
            description=data.get('description'),
            country=data.get('country'),
            website=data.get('website'),
            founded_year=data.get('founded_year'),
            employee_count=data.get('employee_count'),
            market_cap=data.get('market_cap'),
            esg_score=data.get('esg_score')
        )
        
        # Get database connection
        from app import db
        company_model = CompanyModel(db)
        
        # Create company
        company_id = company_model.create(company)
        
        return jsonify({
            'id': company_id,
            'message': 'Company created successfully'
        }), 201
        
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"Error creating company: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/<company_id>', methods=['PUT'])
def update_company(company_id):
    """Update company information"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        # Get database connection
        from app import db
        company_model = CompanyModel(db)
        
        # Update company
        success = company_model.update(company_id, data)
        
        if not success:
            return jsonify({'error': 'Company not found or no changes made'}), 404
        
        return jsonify({'message': 'Company updated successfully'}), 200
        
    except Exception as e:
        logger.error(f"Error updating company: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/<company_id>', methods=['DELETE'])
def delete_company(company_id):
    """Delete a company"""
    try:
        # Get database connection
        from app import db
        company_model = CompanyModel(db)
        
        # Delete company
        success = company_model.delete(company_id)
        
        if not success:
            return jsonify({'error': 'Company not found'}), 404
        
        return jsonify({'message': 'Company deleted successfully'}), 200
        
    except Exception as e:
        logger.error(f"Error deleting company: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/statistics', methods=['GET'])
def get_company_statistics():
    """Get company statistics"""
    try:
        # Get database connection
        from app import db
        company_model = CompanyModel(db)
        
        # Get statistics
        stats = company_model.get_statistics()
        
        return jsonify(stats), 200
        
    except Exception as e:
        logger.error(f"Error getting company statistics: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/initialize', methods=['POST'])
def initialize_demo_companies():
    """Initialize demo companies"""
    try:
        # Get database connection
        from app import db
        company_model = CompanyModel(db)
        
        created_count = 0
        for company_data in DEMO_COMPANIES:
            try:
                company = Company(**company_data)
                company_model.create(company)
                created_count += 1
            except ValueError:
                # Company already exists, skip
                continue
        
        return jsonify({
            'message': f'Initialized {created_count} demo companies',
            'total_companies': len(DEMO_COMPANIES)
        }), 200
        
    except Exception as e:
        logger.error(f"Error initializing demo companies: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/<company_name>/articles/count', methods=['GET'])
def get_company_article_count(company_name):
    """Get article count for a company"""
    try:
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Get statistics
        stats = article_model.get_statistics(company_name)
        
        return jsonify({
            'company_name': company_name,
            'article_count': stats.get('total_articles', 0),
            'sources': stats.get('source_count', 0),
            'avg_word_count': stats.get('avg_word_count', 0)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting company article count: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/watchlist', methods=['GET'])
def get_watchlist():
    """Get company watchlist"""
    try:
        # Get database connection
        from app import db
        
        # Get watchlist
        watchlist_collection = db.watchlist
        cursor = watchlist_collection.find({}).sort('added_at', -1)
        
        watchlist = []
        for item in cursor:
            watchlist.append({
                'id': str(item['_id']),
                'company_name': item['company_name'],
                'added_at': item['added_at'].isoformat() if item.get('added_at') else None,
                'alert_threshold': item.get('alert_threshold'),
                'notifications_enabled': item.get('notifications_enabled', True)
            })
        
        return jsonify({'watchlist': watchlist}), 200
        
    except Exception as e:
        logger.error(f"Error getting watchlist: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/watchlist', methods=['POST'])
def add_to_watchlist():
    """Add company to watchlist"""
    try:
        data = request.get_json()
        
        if not data or not data.get('company_name'):
            return jsonify({'error': 'Company name is required'}), 400
        
        # Get database connection
        from app import db
        watchlist_collection = db.watchlist
        
        # Check if already in watchlist
        existing = watchlist_collection.find_one({'company_name': data['company_name']})
        if existing:
            return jsonify({'error': 'Company already in watchlist'}), 400
        
        # Add to watchlist
        watchlist_item = {
            'company_name': data['company_name'],
            'added_at': datetime.utcnow(),
            'alert_threshold': data.get('alert_threshold', 0.5),
            'notifications_enabled': data.get('notifications_enabled', True)
        }
        
        result = watchlist_collection.insert_one(watchlist_item)
        
        return jsonify({
            'id': str(result.inserted_id),
            'message': 'Company added to watchlist'
        }), 201
        
    except Exception as e:
        logger.error(f"Error adding to watchlist: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@companies_bp.route('/watchlist/<company_name>', methods=['DELETE'])
def remove_from_watchlist(company_name):
    """Remove company from watchlist"""
    try:
        # Get database connection
        from app import db
        watchlist_collection = db.watchlist
        
        # Remove from watchlist
        result = watchlist_collection.delete_one({'company_name': company_name})
        
        if result.deleted_count == 0:
            return jsonify({'error': 'Company not found in watchlist'}), 404
        
        return jsonify({'message': 'Company removed from watchlist'}), 200
        
    except Exception as e:
        logger.error(f"Error removing from watchlist: {e}")
        return jsonify({'error': 'Internal server error'}), 500

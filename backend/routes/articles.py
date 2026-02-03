"""
Articles API Routes
Handles article-related endpoints
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import logging

from models.article import Article, ArticleModel
from models.company import CompanyModel
from services.news_service import NewsService
from services.ai_service import AIService

logger = logging.getLogger(__name__)

articles_bp = Blueprint('articles', __name__)


@articles_bp.route('/', methods=['GET'])
def get_articles():
    """Get articles with optional filtering"""
    try:
        # Query parameters
        company_name = request.args.get('company_name')
        query = request.args.get('q')
        source = request.args.get('source')
        limit = int(request.args.get('limit', 50))
        skip = int(request.args.get('skip', 0))
        
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Get articles based on filters
        if company_name:
            articles = article_model.get_by_company(company_name, limit, skip)
        elif query:
            articles = article_model.search(query, company_name, limit)
        elif source:
            articles = article_model.get_by_source(source, limit)
        else:
            # Get recent articles
            articles = article_model.get_recent_articles(24, limit)
        
        # Convert to JSON
        results = []
        for article in articles:
            results.append({
                'id': str(article._id) if hasattr(article, '_id') else None,
                'title': article.title,
                'description': article.description,
                'content': article.content,
                'source': article.source,
                'author': article.author,
                'published_at': article.published_at.isoformat() if article.published_at else None,
                'url': article.url,
                'image_url': article.image_url,
                'company_name': article.company_name,
                'tags': article.tags,
                'language': article.language,
                'word_count': article.word_count,
                'created_at': article.created_at.isoformat() if article.created_at else None
            })
        
        return jsonify({
            'articles': results,
            'filters': {
                'company_name': company_name,
                'query': query,
                'source': source
            },
            'pagination': {
                'limit': limit,
                'skip': skip,
                'total': len(results)
            }
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting articles: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@articles_bp.route('/<article_id>', methods=['GET'])
def get_article(article_id):
    """Get article by ID"""
    try:
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Get article
        article = article_model.get_by_id(article_id)
        
        if not article:
            return jsonify({'error': 'Article not found'}), 404
        
        return jsonify({
            'id': str(article._id) if hasattr(article, '_id') else None,
            'title': article.title,
            'description': article.description,
            'content': article.content,
            'source': article.source,
            'author': article.author,
            'published_at': article.published_at.isoformat() if article.published_at else None,
            'url': article.url,
            'image_url': article.image_url,
            'company_name': article.company_name,
            'tags': article.tags,
            'language': article.language,
            'word_count': article.word_count,
            'created_at': article.created_at.isoformat() if article.created_at else None
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting article: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@articles_bp.route('/fetch', methods=['POST'])
def fetch_articles():
    """Fetch new articles for a company"""
    try:
        data = request.get_json()
        
        if not data or not data.get('company_name'):
            return jsonify({'error': 'Company name is required'}), 400
        
        company_name = data['company_name']
        days = data.get('days', 7)
        
        # Get database connection
        from app import db
        
        # Verify company exists
        company_model = CompanyModel(db)
        company = company_model.get_by_name(company_name)
        
        if not company:
            return jsonify({'error': 'Company not found'}), 404
        
        # Fetch articles
        news_service = NewsService()
        
        # Try real APIs first, fallback to demo data
        try:
            articles_data = news_service.fetch_articles(company_name, days)
        except Exception as e:
            logger.warning(f"Real API fetch failed, using demo data: {e}")
            articles_data = news_service.get_demo_articles(company_name)
        
        if not articles_data:
            return jsonify({'message': 'No articles found'}), 200
        
        # Create article objects
        article_model = ArticleModel(db)
        created_articles = []
        
        for article_data in articles_data:
            try:
                article = Article(
                    title=article_data['title'],
                    description=article_data['description'],
                    content=article_data['content'],
                    source=article_data['source'],
                    author=article_data.get('author'),
                    published_at=article_data['published_at'],
                    url=article_data.get('url'),
                    image_url=article_data.get('image_url'),
                    company_name=article_data['company_name'],
                    tags=article_data.get('tags', []),
                    language=article_data.get('language', 'en')
                )
                
                article_id = article_model.create(article)
                created_articles.append(article_id)
                
            except ValueError as e:
                # Article already exists, skip
                continue
            except Exception as e:
                logger.error(f"Error creating article: {e}")
                continue
        
        return jsonify({
            'message': f'Fetched and created {len(created_articles)} articles',
            'articles_found': len(articles_data),
            'articles_created': len(created_articles),
            'company_name': company_name
        }), 201
        
    except Exception as e:
        logger.error(f"Error fetching articles: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@articles_bp.route('/search', methods=['GET'])
def search_articles():
    """Search articles by query"""
    try:
        query = request.args.get('q', '').strip()
        company_name = request.args.get('company_name')
        limit = int(request.args.get('limit', 20))
        
        if not query:
            return jsonify({'error': 'Search query is required'}), 400
        
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Search articles
        articles = article_model.search(query, company_name, limit)
        
        # Convert to JSON
        results = []
        for article in articles:
            results.append({
                'id': str(article._id) if hasattr(article, '_id') else None,
                'title': article.title,
                'description': article.description,
                'source': article.source,
                'published_at': article.published_at.isoformat() if article.published_at else None,
                'company_name': article.company_name,
                'tags': article.tags,
                'relevance_score': _calculate_relevance_score(query, article)
            })
        
        return jsonify({
            'query': query,
            'company_name': company_name,
            'results': results,
            'total': len(results)
        }), 200
        
    except Exception as e:
        logger.error(f"Error searching articles: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@articles_bp.route('/date-range', methods=['GET'])
def get_articles_by_date_range():
    """Get articles within a date range"""
    try:
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        company_name = request.args.get('company_name')
        limit = int(request.args.get('limit', 100))
        
        if not start_date_str or not end_date_str:
            return jsonify({'error': 'Start date and end date are required'}), 400
        
        try:
            start_date = datetime.fromisoformat(start_date_str.replace('Z', '+00:00'))
            end_date = datetime.fromisoformat(end_date_str.replace('Z', '+00:00'))
        except ValueError:
            return jsonify({'error': 'Invalid date format. Use ISO format (YYYY-MM-DDTHH:MM:SS)'}), 400
        
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Get articles
        articles = article_model.get_by_date_range(start_date, end_date, company_name, limit)
        
        # Convert to JSON
        results = []
        for article in articles:
            results.append({
                'id': str(article._id) if hasattr(article, '_id') else None,
                'title': article.title,
                'description': article.description,
                'source': article.source,
                'published_at': article.published_at.isoformat() if article.published_at else None,
                'company_name': article.company_name,
                'tags': article.tags
            })
        
        return jsonify({
            'date_range': {
                'start_date': start_date_str,
                'end_date': end_date_str
            },
            'company_name': company_name,
            'articles': results,
            'total': len(results)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting articles by date range: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@articles_bp.route('/<article_id>', methods=['PUT'])
def update_article(article_id):
    """Update article information"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Update article
        success = article_model.update(article_id, data)
        
        if not success:
            return jsonify({'error': 'Article not found or no changes made'}), 404
        
        return jsonify({'message': 'Article updated successfully'}), 200
        
    except Exception as e:
        logger.error(f"Error updating article: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@articles_bp.route('/<article_id>', methods=['DELETE'])
def delete_article(article_id):
    """Delete an article"""
    try:
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Delete article
        success = article_model.delete(article_id)
        
        if not success:
            return jsonify({'error': 'Article not found'}), 404
        
        return jsonify({'message': 'Article deleted successfully'}), 200
        
    except Exception as e:
        logger.error(f"Error deleting article: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@articles_bp.route('/statistics', methods=['GET'])
def get_article_statistics():
    """Get article statistics"""
    try:
        company_name = request.args.get('company_name')
        
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Get statistics
        stats = article_model.get_statistics(company_name)
        
        # Format dates
        if stats.get('earliest_date'):
            stats['earliest_date'] = stats['earliest_date'].isoformat()
        if stats.get('latest_date'):
            stats['latest_date'] = stats['latest_date'].isoformat()
        
        return jsonify(stats), 200
        
    except Exception as e:
        logger.error(f"Error getting article statistics: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@articles_bp.route('/trending-topics', methods=['GET'])
def get_trending_topics():
    """Get trending topics from articles"""
    try:
        company_name = request.args.get('company_name')
        limit = int(request.args.get('limit', 10))
        
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Get trending topics
        topics = article_model.get_trending_topics(company_name, limit)
        
        return jsonify({
            'company_name': company_name,
            'trending_topics': topics,
            'total': len(topics)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting trending topics: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@articles_bp.route('/sources', methods=['GET'])
def get_article_sources():
    """Get list of article sources"""
    try:
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Get statistics to extract sources
        stats = article_model.get_statistics()
        
        # Get distinct sources
        pipeline = [
            {'$group': {'_id': '$source', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': 50}
        ]
        
        from pymongo import MongoClient
        client = MongoClient(app.config['MONGODB_URI'])
        db = client.esg_analyzer
        
        sources = list(db.articles.aggregate(pipeline))
        
        return jsonify({
            'sources': [{'name': source['_id'], 'article_count': source['count']} for source in sources],
            'total': len(sources)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting article sources: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@articles_bp.route('/bulk', methods=['POST'])
def bulk_create_articles():
    """Create multiple articles at once"""
    try:
        data = request.get_json()
        
        if not data or not data.get('articles'):
            return jsonify({'error': 'Articles array is required'}), 400
        
        articles_data = data['articles']
        
        # Create article objects
        articles = []
        for article_data in articles_data:
            article = Article(
                title=article_data['title'],
                description=article_data['description'],
                content=article_data['content'],
                source=article_data['source'],
                author=article_data.get('author'),
                published_at=article_data.get('published_at', datetime.utcnow()),
                url=article_data.get('url'),
                image_url=article_data.get('image_url'),
                company_name=article_data['company_name'],
                tags=article_data.get('tags', []),
                language=article_data.get('language', 'en')
            )
            articles.append(article)
        
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Bulk create
        article_ids = article_model.bulk_create(articles)
        
        return jsonify({
            'message': f'Created {len(article_ids)} articles',
            'article_ids': article_ids
        }), 201
        
    except Exception as e:
        logger.error(f"Error bulk creating articles: {e}")
        return jsonify({'error': 'Internal server error'}), 500


def _calculate_relevance_score(query: str, article) -> float:
    """Calculate relevance score for search results"""
    query_lower = query.lower()
    title_lower = article.title.lower()
    description_lower = article.description.lower()
    content_lower = article.content.lower() if article.content else ''
    
    score = 0.0
    
    # Title matches (highest weight)
    if query_lower in title_lower:
        score += 1.0
    
    # Description matches (medium weight)
    if query_lower in description_lower:
        score += 0.5
    
    # Content matches (lower weight)
    if query_lower in content_lower:
        score += 0.3
    
    # Tag matches
    if article.tags:
        for tag in article.tags:
            if query_lower in tag.lower():
                score += 0.2
    
    return min(score, 1.0)

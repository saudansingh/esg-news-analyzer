"""
Analysis API Routes
Handles sentiment analysis and ESG categorization endpoints
"""

from flask import Blueprint, request, jsonify
import logging

from models.sentiment import SentimentAnalysis, SentimentModel
from models.esg_category import ESGCategory, ESGCategoryModel
from models.article import ArticleModel
from services.ai_service import AIService

logger = logging.getLogger(__name__)

analysis_bp = Blueprint('analysis', __name__)


@analysis_bp.route('/sentiment', methods=['POST'])
def analyze_sentiment():
    """Analyze sentiment for text or article"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        text = data.get('text')
        article_id = data.get('article_id')
        
        if not text and not article_id:
            return jsonify({'error': 'Either text or article_id is required'}), 400
        
        # Get text from article if article_id provided
        if article_id and not text:
            from app import db
            article_model = ArticleModel(db)
            article = article_model.get_by_id(article_id)
            
            if not article:
                return jsonify({'error': 'Article not found'}), 404
            
            text = f"{article.title} {article.description} {article.content}"
        
        if not text:
            return jsonify({'error': 'No text to analyze'}), 400
        
        # Analyze sentiment
        ai_service = AIService()
        result = ai_service.analyze_sentiment(text)
        
        # Save to database if article_id provided
        if article_id:
            from app import db
            sentiment_model = SentimentModel(db)
            
            sentiment_analysis = SentimentAnalysis(
                article_id=article_id,
                sentiment=result['sentiment'],
                confidence=result['confidence'],
                sentiment_score=result['sentiment_score'],
                analysis_method=result.get('analysis_method', 'unknown'),
                positive_keywords=result.get('positive_keywords', []),
                negative_keywords=result.get('negative_keywords', []),
                emotion_scores=result.get('emotion_scores', {}),
                processing_time=result.get('processing_time')
            )
            
            sentiment_id = sentiment_model.create(sentiment_analysis)
            result['sentiment_id'] = sentiment_id
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error analyzing sentiment: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/categorize', methods=['POST'])
def categorize_esg():
    """Categorize text or article into ESG categories"""
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'Request body is required'}), 400
        
        text = data.get('text')
        article_id = data.get('article_id')
        
        if not text and not article_id:
            return jsonify({'error': 'Either text or article_id is required'}), 400
        
        # Get text from article if article_id provided
        if article_id and not text:
            from app import db
            article_model = ArticleModel(db)
            article = article_model.get_by_id(article_id)
            
            if not article:
                return jsonify({'error': 'Article not found'}), 404
            
            text = f"{article.title} {article.description} {article.content}"
        
        if not text:
            return jsonify({'error': 'No text to categorize'}), 400
        
        # Categorize ESG
        ai_service = AIService()
        result = ai_service.categorize_esg(text)
        
        # Save to database if article_id provided
        if article_id:
            from app import db
            esg_model = ESGCategoryModel(db)
            
            esg_category = ESGCategory(
                article_id=article_id,
                category=result['category'],
                confidence=result['confidence'],
                classification_method=result.get('classification_method', 'unknown'),
                subcategories=result.get('subcategories', []),
                key_topics=result.get('key_topics', []),
                category_scores=result.get('category_scores', {}),
                reasoning=result.get('reasoning'),
                processing_time=result.get('processing_time')
            )
            
            esg_id = esg_model.create(esg_category)
            result['esg_id'] = esg_id
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error categorizing ESG: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/article/<article_id>', methods=['GET'])
def get_article_analysis(article_id):
    """Get sentiment and ESG analysis for an article"""
    try:
        # Get database connection
        from app import db
        
        sentiment_model = SentimentModel(db)
        esg_model = ESGCategoryModel(db)
        
        # Get sentiment analysis
        sentiment = sentiment_model.get_by_article_id(article_id)
        
        # Get ESG category
        esg_category = esg_model.get_by_article_id(article_id)
        
        result = {
            'article_id': article_id,
            'sentiment_analysis': None,
            'esg_category': None
        }
        
        if sentiment:
            result['sentiment_analysis'] = {
                'sentiment': sentiment.sentiment,
                'confidence': sentiment.confidence,
                'sentiment_score': sentiment.sentiment_score,
                'analysis_method': sentiment.analysis_method,
                'positive_keywords': sentiment.positive_keywords,
                'negative_keywords': sentiment.negative_keywords,
                'emotion_scores': sentiment.emotion_scores,
                'processing_time': sentiment.processing_time,
                'created_at': sentiment.created_at.isoformat() if sentiment.created_at else None
            }
        
        if esg_category:
            result['esg_category'] = {
                'category': esg_category.category,
                'confidence': esg_category.confidence,
                'classification_method': esg_category.classification_method,
                'subcategories': esg_category.subcategories,
                'key_topics': esg_category.key_topics,
                'category_scores': esg_category.category_scores,
                'reasoning': esg_category.reasoning,
                'processing_time': esg_category.processing_time,
                'created_at': esg_category.created_at.isoformat() if esg_category.created_at else None
            }
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"Error getting article analysis: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/sentiment/distribution', methods=['GET'])
def get_sentiment_distribution():
    """Get sentiment distribution"""
    try:
        company_name = request.args.get('company_name')
        
        # Get database connection
        from app import db
        sentiment_model = SentimentModel(db)
        
        # Get distribution
        distribution = sentiment_model.get_sentiment_distribution(company_name)
        
        return jsonify({
            'company_name': company_name,
            'sentiment_distribution': distribution,
            'total_analyzed': sum(distribution.values())
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting sentiment distribution: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/esg/distribution', methods=['GET'])
def get_esg_distribution():
    """Get ESG category distribution"""
    try:
        company_name = request.args.get('company_name')
        
        # Get database connection
        from app import db
        esg_model = ESGCategoryModel(db)
        
        # Get distribution
        distribution = esg_model.get_esg_distribution(company_name)
        
        return jsonify({
            'company_name': company_name,
            'esg_distribution': distribution,
            'total_analyzed': sum(distribution.values())
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting ESG distribution: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/sentiment/trends', methods=['GET'])
def get_sentiment_trends():
    """Get sentiment trends over time"""
    try:
        company_name = request.args.get('company_name')
        days = int(request.args.get('days', 30))
        
        # Get database connection
        from app import db
        sentiment_model = SentimentModel(db)
        
        # Get trends
        trends = sentiment_model.get_sentiment_trends(company_name, days)
        
        return jsonify({
            'company_name': company_name,
            'days': days,
            'trends': trends
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting sentiment trends: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/esg/trends', methods=['GET'])
def get_esg_trends():
    """Get ESG category trends over time"""
    try:
        company_name = request.args.get('company_name')
        days = int(request.args.get('days', 30))
        
        # Get database connection
        from app import db
        esg_model = ESGCategoryModel(db)
        
        # Get trends
        trends = esg_model.get_esg_trends(company_name, days)
        
        return jsonify({
            'company_name': company_name,
            'days': days,
            'trends': trends
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting ESG trends: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/sentiment/keywords', methods=['GET'])
def get_sentiment_keywords():
    """Get top keywords by sentiment"""
    try:
        sentiment = request.args.get('sentiment')
        limit = int(request.args.get('limit', 20))
        
        # Get database connection
        from app import db
        sentiment_model = SentimentModel(db)
        
        # Get keywords
        keywords = sentiment_model.get_top_keywords(sentiment, limit)
        
        return jsonify({
            'sentiment_filter': sentiment,
            'keywords': keywords,
            'total': len(keywords)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting sentiment keywords: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/esg/subcategories', methods=['GET'])
def get_esg_subcategories():
    """Get top ESG subcategories"""
    try:
        category = request.args.get('category')
        limit = int(request.args.get('limit', 20))
        
        # Get database connection
        from app import db
        esg_model = ESGCategoryModel(db)
        
        # Get subcategories
        subcategories = esg_model.get_top_subcategories(category, limit)
        
        return jsonify({
            'category_filter': category,
            'subcategories': subcategories,
            'total': len(subcategories)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting ESG subcategories: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/esg/topics', methods=['GET'])
def get_esg_topics():
    """Get top ESG key topics"""
    try:
        category = request.args.get('category')
        limit = int(request.args.get('limit', 20))
        
        # Get database connection
        from app import db
        esg_model = ESGCategoryModel(db)
        
        # Get topics
        topics = esg_model.get_top_topics(category, limit)
        
        return jsonify({
            'category_filter': category,
            'topics': topics,
            'total': len(topics)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting ESG topics: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/summary/<company_name>', methods=['GET'])
def generate_company_summary(company_name):
    """Generate AI-powered ESG summary for a company"""
    try:
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Get recent articles for the company
        articles = article_model.get_by_company(company_name, limit=20)
        
        if not articles:
            return jsonify({'error': 'No articles found for this company'}), 404
        
        # Convert articles to dict format
        articles_data = []
        for article in articles:
            articles_data.append({
                'title': article.title,
                'description': article.description,
                'content': article.content,
                'published_at': article.published_at.isoformat() if article.published_at else None,
                'source': article.source,
                'tags': article.tags
            })
        
        # Generate summary
        ai_service = AIService()
        summary = ai_service.generate_summary(articles_data, company_name)
        
        return jsonify({
            'company_name': company_name,
            'summary': summary,
            'articles_analyzed': len(articles_data),
            'generated_at': _get_current_timestamp()
        }), 200
        
    except Exception as e:
        logger.error(f"Error generating company summary: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/statistics', methods=['GET'])
def get_analysis_statistics():
    """Get analysis statistics"""
    try:
        company_name = request.args.get('company_name')
        
        # Get database connection
        from app import db
        sentiment_model = SentimentModel(db)
        esg_model = ESGCategoryModel(db)
        
        # Get statistics
        sentiment_stats = sentiment_model.get_statistics(company_name)
        esg_stats = esg_model.get_statistics(company_name)
        
        # Get emotion distribution
        emotion_distribution = sentiment_model.get_emotion_distribution(company_name)
        
        # Get ESG scores distribution
        esg_scores = esg_model.get_category_scores_distribution(company_name)
        
        return jsonify({
            'company_name': company_name,
            'sentiment_statistics': sentiment_stats,
            'esg_statistics': esg_stats,
            'emotion_distribution': emotion_distribution,
            'esg_scores_distribution': esg_scores
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting analysis statistics: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@analysis_bp.route('/bulk/analyze', methods=['POST'])
def bulk_analyze_articles():
    """Analyze multiple articles for sentiment and ESG"""
    try:
        data = request.get_json()
        
        if not data or not data.get('article_ids'):
            return jsonify({'error': 'Article IDs array is required'}), 400
        
        article_ids = data['article_ids']
        analyze_sentiment_flag = data.get('analyze_sentiment', True)
        analyze_esg_flag = data.get('analyze_esg', True)
        
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        sentiment_model = SentimentModel(db)
        esg_model = ESGCategoryModel(db)
        
        ai_service = AIService()
        
        results = {
            'processed': 0,
            'sentiment_analyzed': 0,
            'esg_categorized': 0,
            'errors': []
        }
        
        for article_id in article_ids:
            try:
                # Get article
                article = article_model.get_by_id(article_id)
                if not article:
                    results['errors'].append(f'Article {article_id} not found')
                    continue
                
                text = f"{article.title} {article.description} {article.content}"
                
                # Analyze sentiment
                if analyze_sentiment_flag:
                    try:
                        sentiment_result = ai_service.analyze_sentiment(text)
                        
                        sentiment_analysis = SentimentAnalysis(
                            article_id=article_id,
                            sentiment=sentiment_result['sentiment'],
                            confidence=sentiment_result['confidence'],
                            sentiment_score=sentiment_result['sentiment_score'],
                            analysis_method=sentiment_result.get('analysis_method', 'unknown'),
                            positive_keywords=sentiment_result.get('positive_keywords', []),
                            negative_keywords=sentiment_result.get('negative_keywords', []),
                            emotion_scores=sentiment_result.get('emotion_scores', {}),
                            processing_time=sentiment_result.get('processing_time')
                        )
                        
                        sentiment_model.create(sentiment_analysis)
                        results['sentiment_analyzed'] += 1
                        
                    except Exception as e:
                        results['errors'].append(f'Sentiment analysis failed for {article_id}: {str(e)}')
                
                # Categorize ESG
                if analyze_esg_flag:
                    try:
                        esg_result = ai_service.categorize_esg(text)
                        
                        esg_category = ESGCategory(
                            article_id=article_id,
                            category=esg_result['category'],
                            confidence=esg_result['confidence'],
                            classification_method=esg_result.get('classification_method', 'unknown'),
                            subcategories=esg_result.get('subcategories', []),
                            key_topics=esg_result.get('key_topics', []),
                            category_scores=esg_result.get('category_scores', {}),
                            reasoning=esg_result.get('reasoning'),
                            processing_time=esg_result.get('processing_time')
                        )
                        
                        esg_model.create(esg_category)
                        results['esg_categorized'] += 1
                        
                    except Exception as e:
                        results['errors'].append(f'ESG categorization failed for {article_id}: {str(e)}')
                
                results['processed'] += 1
                
            except Exception as e:
                results['errors'].append(f'Failed to process article {article_id}: {str(e)}')
        
        return jsonify(results), 200
        
    except Exception as e:
        logger.error(f"Error in bulk analysis: {e}")
        return jsonify({'error': 'Internal server error'}), 500


def _get_current_timestamp():
    """Get current timestamp in ISO format"""
    from datetime import datetime
    return datetime.utcnow().isoformat()

"""
Dashboard API Routes
Handles dashboard data and visualization endpoints
"""

from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import logging

from models.article import ArticleModel
from models.company import CompanyModel
from models.sentiment import SentimentModel
from models.esg_category import ESGCategoryModel
from services.ai_service import AIService

logger = logging.getLogger(__name__)

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/<company_name>', methods=['GET'])
def get_dashboard_data(company_name):
    """Get comprehensive dashboard data for a company"""
    try:
        # Get query parameters
        days = int(request.args.get('days', 30))
        include_summary = request.args.get('include_summary', 'true').lower() == 'true'
        
        # Get database connection
        from app import db
        
        article_model = ArticleModel(db)
        company_model = CompanyModel(db)
        sentiment_model = SentimentModel(db)
        esg_model = ESGCategoryModel(db)
        
        # Verify company exists
        company = company_model.get_by_name(company_name)
        if not company:
            return jsonify({'error': 'Company not found'}), 404
        
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Get articles
        articles = article_model.get_by_date_range(start_date, end_date, company_name, limit=100)
        
        # Get sentiment distribution
        sentiment_distribution = sentiment_model.get_sentiment_distribution(company_name)
        
        # Get ESG distribution
        esg_distribution = esg_model.get_esg_distribution(company_name)
        
        # Get sentiment trends
        sentiment_trends = sentiment_model.get_sentiment_trends(company_name, days)
        
        # Get ESG trends
        esg_trends = esg_model.get_esg_trends(company_name, days)
        
        # Get statistics
        article_stats = article_model.get_statistics(company_name)
        sentiment_stats = sentiment_model.get_statistics(company_name)
        esg_stats = esg_model.get_statistics(company_name)
        
        # Get trending topics
        trending_topics = article_model.get_trending_topics(company_name, limit=10)
        
        # Get emotion distribution
        emotion_distribution = sentiment_model.get_emotion_distribution(company_name)
        
        # Get ESG scores
        esg_scores = esg_model.get_category_scores_distribution(company_name)
        
        # Build dashboard response
        dashboard_data = {
            'company': {
                'name': company.name,
                'ticker': company.ticker,
                'sector': company.sector,
                'industry': company.industry,
                'esg_score': company.esg_score
            },
            'period': {
                'start_date': start_date.isoformat(),
                'end_date': end_date.isoformat(),
                'days': days
            },
            'overview': {
                'total_articles': len(articles),
                'articles_analyzed_sentiment': sentiment_stats.get('total_analyses', 0),
                'articles_categorized_esg': esg_stats.get('total_categories', 0),
                'unique_sources': article_stats.get('source_count', 0),
                'avg_sentiment_confidence': sentiment_stats.get('avg_confidence', 0),
                'avg_esg_confidence': esg_stats.get('avg_confidence', 0)
            },
            'sentiment': {
                'distribution': sentiment_distribution,
                'trends': sentiment_trends,
                'statistics': sentiment_stats,
                'emotion_distribution': emotion_distribution
            },
            'esg': {
                'distribution': esg_distribution,
                'trends': esg_trends,
                'statistics': esg_stats,
                'category_scores': esg_scores
            },
            'content': {
                'trending_topics': trending_topics,
                'recent_articles': [
                    {
                        'id': str(article._id) if hasattr(article, '_id') else None,
                        'title': article.title,
                        'description': article.description,
                        'source': article.source,
                        'published_at': article.published_at.isoformat() if article.published_at else None,
                        'tags': article.tags
                    }
                    for article in articles[:10]  # Last 10 articles
                ]
            }
        }
        
        # Add AI summary if requested
        if include_summary and articles:
            try:
                ai_service = AIService()
                articles_data = [
                    {
                        'title': article.title,
                        'description': article.description,
                        'content': article.content,
                        'published_at': article.published_at.isoformat() if article.published_at else None,
                        'source': article.source,
                        'tags': article.tags
                    }
                    for article in articles
                ]
                summary = ai_service.generate_summary(articles_data, company_name)
                dashboard_data['ai_summary'] = summary
            except Exception as e:
                logger.error(f"Error generating AI summary: {e}")
                dashboard_data['ai_summary'] = None
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        logger.error(f"Error getting dashboard data: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@dashboard_bp.route('/overview', methods=['GET'])
def get_dashboard_overview():
    """Get overview data for all companies"""
    try:
        # Get database connection
        from app import db
        
        company_model = CompanyModel(db)
        article_model = ArticleModel(db)
        sentiment_model = SentimentModel(db)
        esg_model = ESGCategoryModel(db)
        
        # Get overall statistics
        company_stats = company_model.get_statistics()
        article_stats = article_model.get_statistics()
        sentiment_stats = sentiment_model.get_statistics()
        esg_stats = esg_model.get_statistics()
        
        # Get top companies by article count
        pipeline = [
            {'$group': {'_id': '$company_name', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': 10}
        ]
        
        top_companies = list(db.articles.aggregate(pipeline))
        
        # Get recent activity
        recent_articles = article_model.get_recent_articles(24, limit=20)
        
        # Get sentiment trends for all companies
        sentiment_trends = sentiment_model.get_sentiment_trends(days=7)
        
        # Get ESG trends for all companies
        esg_trends = esg_model.get_esg_trends(days=7)
        
        overview_data = {
            'statistics': {
                'total_companies': company_stats.get('total_companies', 0),
                'total_articles': article_stats.get('total_articles', 0),
                'total_sentiment_analyses': sentiment_stats.get('total_analyses', 0),
                'total_esg_categorizations': esg_stats.get('total_categories', 0),
                'avg_esg_score': company_stats.get('avg_esg_score', 0),
                'unique_sources': article_stats.get('source_count', 0)
            },
            'top_companies': [
                {
                    'name': company['_id'],
                    'article_count': company['count']
                }
                for company in top_companies
            ],
            'recent_activity': [
                {
                    'id': str(article._id) if hasattr(article, '_id') else None,
                    'title': article.title,
                    'company_name': article.company_name,
                    'source': article.source,
                    'published_at': article.published_at.isoformat() if article.published_at else None
                }
                for article in recent_articles
            ],
            'trends': {
                'sentiment': sentiment_trends,
                'esg': esg_trends
            }
        }
        
        return jsonify(overview_data), 200
        
    except Exception as e:
        logger.error(f"Error getting dashboard overview: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@dashboard_bp.route('/trends', methods=['GET'])
def get_trends():
    """Get trends data for charts"""
    try:
        company_name = request.args.get('company_name')
        days = int(request.args.get('days', 30))
        trend_type = request.args.get('type', 'all')  # 'sentiment', 'esg', 'all'
        
        # Get database connection
        from app import db
        sentiment_model = SentimentModel(db)
        esg_model = ESGCategoryModel(db)
        
        trends_data = {
            'company_name': company_name,
            'period': days,
            'sentiment_trends': None,
            'esg_trends': None
        }
        
        if trend_type in ['sentiment', 'all']:
            trends_data['sentiment_trends'] = sentiment_model.get_sentiment_trends(company_name, days)
        
        if trend_type in ['esg', 'all']:
            trends_data['esg_trends'] = esg_model.get_esg_trends(company_name, days)
        
        return jsonify(trends_data), 200
        
    except Exception as e:
        logger.error(f"Error getting trends: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@dashboard_bp.route('/charts/sentiment-pie', methods=['GET'])
def get_sentiment_pie_chart():
    """Get data for sentiment pie chart"""
    try:
        company_name = request.args.get('company_name')
        
        # Get database connection
        from app import db
        sentiment_model = SentimentModel(db)
        
        # Get distribution
        distribution = sentiment_model.get_sentiment_distribution(company_name)
        
        # Format for Chart.js pie chart
        chart_data = {
            'labels': list(distribution.keys()),
            'datasets': [{
                'data': list(distribution.values()),
                'backgroundColor': [
                    '#4CAF50',  # Green for positive
                    '#F44336',  # Red for negative
                    '#FF9800'   # Orange for neutral
                ],
                'borderWidth': 2,
                'borderColor': '#ffffff'
            }]
        }
        
        return jsonify({
            'company_name': company_name,
            'chart_data': chart_data,
            'total': sum(distribution.values())
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting sentiment pie chart data: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@dashboard_bp.route('/charts/esg-bar', methods=['GET'])
def get_esg_bar_chart():
    """Get data for ESG bar chart"""
    try:
        company_name = request.args.get('company_name')
        
        # Get database connection
        from app import db
        esg_model = ESGCategoryModel(db)
        
        # Get distribution
        distribution = esg_model.get_esg_distribution(company_name)
        
        # Format for Chart.js bar chart
        chart_data = {
            'labels': list(distribution.keys()),
            'datasets': [{
                'label': 'Number of Articles',
                'data': list(distribution.values()),
                'backgroundColor': [
                    '#2196F3',  # Blue for environmental
                    '#4CAF50',  # Green for social
                    '#FF9800'   # Orange for governance
                ],
                'borderWidth': 2,
                'borderColor': '#ffffff'
            }]
        }
        
        return jsonify({
            'company_name': company_name,
            'chart_data': chart_data,
            'total': sum(distribution.values())
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting ESG bar chart data: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@dashboard_bp.route('/charts/timeline', methods=['GET'])
def get_timeline_chart():
    """Get data for timeline chart"""
    try:
        company_name = request.args.get('company_name')
        days = int(request.args.get('days', 30))
        
        # Get database connection
        from app import db
        article_model = ArticleModel(db)
        
        # Calculate date range
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Get articles
        articles = article_model.get_by_date_range(start_date, end_date, company_name, limit=100)
        
        # Group articles by date
        timeline_data = {}
        for article in articles:
            date_str = article.published_at.strftime('%Y-%m-%d')
            if date_str not in timeline_data:
                timeline_data[date_str] = []
            timeline_data[date_str].append({
                'title': article.title,
                'source': article.source,
                'tags': article.tags
            })
        
        # Format for timeline visualization
        timeline = []
        for date_str, articles_list in sorted(timeline_data.items()):
            timeline.append({
                'date': date_str,
                'article_count': len(articles_list),
                'articles': articles_list[:5]  # Limit to 5 articles per date
            })
        
        return jsonify({
            'company_name': company_name,
            'period': f'{days} days',
            'timeline': timeline,
            'total_articles': len(articles)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting timeline chart data: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@dashboard_bp.route('/charts/emotions', methods=['GET'])
def get_emotion_chart():
    """Get data for emotion distribution chart"""
    try:
        company_name = request.args.get('company_name')
        
        # Get database connection
        from app import db
        sentiment_model = SentimentModel(db)
        
        # Get emotion distribution
        emotions = sentiment_model.get_emotion_distribution(company_name)
        
        # Format for Chart.js radar chart
        chart_data = {
            'labels': list(emotions.keys()),
            'datasets': [{
                'label': 'Emotion Scores',
                'data': list(emotions.values()),
                'backgroundColor': 'rgba(33, 150, 243, 0.2)',
                'borderColor': 'rgba(33, 150, 243, 1)',
                'pointBackgroundColor': 'rgba(33, 150, 243, 1)',
                'pointBorderColor': '#fff',
                'pointHoverBackgroundColor': '#fff',
                'pointHoverBorderColor': 'rgba(33, 150, 243, 1)'
            }]
        }
        
        return jsonify({
            'company_name': company_name,
            'chart_data': chart_data
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting emotion chart data: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@dashboard_bp.route('/alerts', methods=['GET'])
def get_alerts():
    """Get ESG alerts and notifications"""
    try:
        company_name = request.args.get('company_name')
        threshold = float(request.args.get('threshold', 0.7))  # Negative sentiment threshold
        
        # Get database connection
        from app import db
        sentiment_model = SentimentModel(db)
        esg_model = ESGCategoryModel(db)
        watchlist_collection = db.watchlist
        
        alerts = []
        
        # Get watchlist companies if no specific company
        if not company_name:
            watchlist_cursor = watchlist_collection.find({'notifications_enabled': True})
            watchlist_companies = [item['company_name'] for item in watchlist_cursor]
        else:
            watchlist_companies = [company_name]
        
        for company in watchlist_companies:
            try:
                # Get recent negative sentiment
                negative_sentiments = sentiment_model.get_by_sentiment('negative', limit=10)
                
                # Filter by company and recent articles
                for sentiment in negative_sentiments:
                    if sentiment.confidence >= threshold:
                        # Get article details
                        from models.article import ArticleModel
                        article_model = ArticleModel(db)
                        article = article_model.get_by_id(sentiment.article_id)
                        
                        if article and article.company_name == company:
                            alerts.append({
                                'type': 'negative_sentiment',
                                'severity': 'high' if sentiment.confidence >= 0.8 else 'medium',
                                'company_name': company,
                                'article_id': sentiment.article_id,
                                'article_title': article.title,
                                'sentiment_score': sentiment.sentiment_score,
                                'confidence': sentiment.confidence,
                                'created_at': sentiment.created_at.isoformat() if sentiment.created_at else None,
                                'message': f"High negative sentiment detected for {company}: {article.title[:50]}..."
                            })
                
                # Check for governance issues
                governance_categories = esg_model.get_by_category('governance', limit=5)
                for esg_cat in governance_categories:
                    # Get article details
                    from models.article import ArticleModel
                    article_model = ArticleModel(db)
                    article = article_model.get_by_id(esg_cat.article_id)
                    
                    if article and article.company_name == company and esg_cat.confidence >= threshold:
                        alerts.append({
                            'type': 'governance_issue',
                            'severity': 'medium',
                            'company_name': company,
                            'article_id': esg_cat.article_id,
                            'article_title': article.title,
                            'confidence': esg_cat.confidence,
                            'subcategories': esg_cat.subcategories,
                            'created_at': esg_cat.created_at.isoformat() if esg_cat.created_at else None,
                            'message': f"Governance issue detected for {company}: {article.title[:50]}..."
                        })
                
            except Exception as e:
                logger.error(f"Error processing alerts for {company}: {e}")
                continue
        
        # Sort alerts by creation time (most recent first)
        alerts.sort(key=lambda x: x.get('created_at', ''), reverse=True)
        
        return jsonify({
            'alerts': alerts[:50],  # Limit to 50 most recent alerts
            'threshold': threshold,
            'total_alerts': len(alerts)
        }), 200
        
    except Exception as e:
        logger.error(f"Error getting alerts: {e}")
        return jsonify({'error': 'Internal server error'}), 500


@dashboard_bp.route('/comparison', methods=['GET'])
def get_company_comparison():
    """Compare ESG metrics across multiple companies"""
    try:
        companies = request.args.get('companies', '').split(',')
        companies = [c.strip() for c in companies if c.strip()]
        
        if len(companies) < 2:
            return jsonify({'error': 'At least 2 companies are required for comparison'}), 400
        
        # Get database connection
        from app import db
        company_model = CompanyModel(db)
        sentiment_model = SentimentModel(db)
        esg_model = ESGCategoryModel(db)
        
        comparison_data = {
            'companies': [],
            'comparison_metrics': {}
        }
        
        for company_name in companies:
            try:
                # Get company info
                company = company_model.get_by_name(company_name)
                if not company:
                    continue
                
                # Get metrics
                sentiment_dist = sentiment_model.get_sentiment_distribution(company_name)
                esg_dist = esg_model.get_esg_distribution(company_name)
                sentiment_stats = sentiment_model.get_statistics(company_name)
                esg_stats = esg_model.get_statistics(company_name)
                
                company_data = {
                    'name': company.name,
                    'ticker': company.ticker,
                    'sector': company.sector,
                    'esg_score': company.esg_score,
                    'metrics': {
                        'sentiment_distribution': sentiment_dist,
                        'esg_distribution': esg_dist,
                        'avg_sentiment_confidence': sentiment_stats.get('avg_confidence', 0),
                        'avg_esg_confidence': esg_stats.get('avg_confidence', 0),
                        'total_articles_analyzed': sentiment_stats.get('total_analyses', 0)
                    }
                }
                
                comparison_data['companies'].append(company_data)
                
            except Exception as e:
                logger.error(f"Error getting comparison data for {company_name}: {e}")
                continue
        
        # Calculate comparison metrics
        if len(comparison_data['companies']) >= 2:
            comparison_data['comparison_metrics'] = _calculate_comparison_metrics(comparison_data['companies'])
        
        return jsonify(comparison_data), 200
        
    except Exception as e:
        logger.error(f"Error getting company comparison: {e}")
        return jsonify({'error': 'Internal server error'}), 500


def _calculate_comparison_metrics(companies_data):
    """Calculate comparison metrics between companies"""
    metrics = {
        'highest_esg_score': {'company': None, 'score': 0},
        'most_positive_sentiment': {'company': None, 'percentage': 0},
        'most_analyzed_articles': {'company': None, 'count': 0},
        'environmental_focus': {'company': None, 'percentage': 0},
        'social_focus': {'company': None, 'percentage': 0},
        'governance_focus': {'company': None, 'percentage': 0}
    }
    
    for company in companies_data:
        name = company['name']
        company_metrics = company['metrics']
        
        # Highest ESG score
        if company.get('esg_score', 0) > metrics['highest_esg_score']['score']:
            metrics['highest_esg_score'] = {'company': name, 'score': company.get('esg_score', 0)}
        
        # Most positive sentiment
        sentiment_dist = company_metrics.get('sentiment_distribution', {})
        total_sentiment = sum(sentiment_dist.values())
        if total_sentiment > 0:
            positive_percentage = (sentiment_dist.get('positive', 0) / total_sentiment) * 100
            if positive_percentage > metrics['most_positive_sentiment']['percentage']:
                metrics['most_positive_sentiment'] = {'company': name, 'percentage': positive_percentage}
        
        # Most analyzed articles
        article_count = company_metrics.get('total_articles_analyzed', 0)
        if article_count > metrics['most_analyzed_articles']['count']:
            metrics['most_analyzed_articles'] = {'company': name, 'count': article_count}
        
        # ESG focus areas
        esg_dist = company_metrics.get('esg_distribution', {})
        total_esg = sum(esg_dist.values())
        if total_esg > 0:
            env_percentage = (esg_dist.get('environmental', 0) / total_esg) * 100
            soc_percentage = (esg_dist.get('social', 0) / total_esg) * 100
            gov_percentage = (esg_dist.get('governance', 0) / total_esg) * 100
            
            if env_percentage > metrics['environmental_focus']['percentage']:
                metrics['environmental_focus'] = {'company': name, 'percentage': env_percentage}
            if soc_percentage > metrics['social_focus']['percentage']:
                metrics['social_focus'] = {'company': name, 'percentage': soc_percentage}
            if gov_percentage > metrics['governance_focus']['percentage']:
                metrics['governance_focus'] = {'company': name, 'percentage': gov_percentage}
    
    return metrics

"""
Sentiment Analysis Model
MongoDB document schema for sentiment analysis results
"""

from datetime import datetime
from typing import Optional, Dict, Any
from dataclasses import dataclass
import json


@dataclass
class SentimentAnalysis:
    """Sentiment analysis data model"""
    
    article_id: str
    sentiment: str  # 'positive', 'negative', 'neutral'
    confidence: float  # 0.0 to 1.0
    sentiment_score: float  # -1.0 to 1.0
    analysis_method: str  # 'openai', 'huggingface', 'textblob'
    positive_keywords: list = None
    negative_keywords: list = None
    neutral_keywords: list = None
    emotion_scores: Dict[str, float] = None  # joy, anger, fear, sadness, etc.
    processing_time: float = None  # in seconds
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.positive_keywords is None:
            self.positive_keywords = []
        if self.negative_keywords is None:
            self.negative_keywords = []
        if self.neutral_keywords is None:
            self.neutral_keywords = []
        if self.emotion_scores is None:
            self.emotion_scores = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for MongoDB storage"""
        return {
            'article_id': self.article_id,
            'sentiment': self.sentiment,
            'confidence': self.confidence,
            'sentiment_score': self.sentiment_score,
            'analysis_method': self.analysis_method,
            'positive_keywords': self.positive_keywords,
            'negative_keywords': self.negative_keywords,
            'neutral_keywords': self.neutral_keywords,
            'emotion_scores': self.emotion_scores,
            'processing_time': self.processing_time,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'SentimentAnalysis':
        """Create SentimentAnalysis instance from dictionary"""
        # Handle datetime conversion
        if 'created_at' in data and isinstance(data['created_at'], str):
            data['created_at'] = datetime.fromisoformat(data['created_at'].replace('Z', '+00:00'))
        
        return cls(**data)
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), default=str)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'SentimentAnalysis':
        """Create SentimentAnalysis instance from JSON string"""
        data = json.loads(json_str)
        return cls.from_dict(data)


class SentimentModel:
    """Sentiment analysis model for database operations"""
    
    def __init__(self, db):
        self.db = db
        self.collection = db.sentiment_analysis
    
    def create(self, sentiment: SentimentAnalysis) -> str:
        """Create a new sentiment analysis"""
        try:
            # Check if sentiment analysis already exists for this article
            existing = self.collection.find_one({'article_id': sentiment.article_id})
            if existing:
                # Update existing analysis
                self.collection.update_one(
                    {'article_id': sentiment.article_id},
                    {'$set': sentiment.to_dict()}
                )
                return str(existing['_id'])
            
            # Insert new sentiment analysis
            result = self.collection.insert_one(sentiment.to_dict())
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Failed to create sentiment analysis: {e}")
    
    def get_by_article_id(self, article_id: str) -> Optional[SentimentAnalysis]:
        """Get sentiment analysis by article ID"""
        try:
            data = self.collection.find_one({'article_id': article_id})
            if data:
                data['_id'] = str(data['_id'])
                return SentimentAnalysis.from_dict(data)
            return None
        except Exception as e:
            raise Exception(f"Failed to get sentiment analysis: {e}")
    
    def get_by_sentiment(self, sentiment: str, limit: int = 50) -> List[SentimentAnalysis]:
        """Get sentiment analyses by sentiment type"""
        try:
            cursor = self.collection.find({
                'sentiment': sentiment
            }).sort('created_at', -1).limit(limit)
            
            analyses = []
            for data in cursor:
                data['_id'] = str(data['_id'])
                analyses.append(SentimentAnalysis.from_dict(data))
            
            return analyses
        except Exception as e:
            raise Exception(f"Failed to get sentiment analyses: {e}")
    
    def get_by_company(self, company_name: str, limit: int = 100) -> List[Dict[str, Any]]:
        """Get sentiment analyses for articles of a specific company"""
        try:
            # Join with articles collection
            pipeline = [
                {
                    '$lookup': {
                        'from': 'articles',
                        'localField': 'article_id',
                        'foreignField': '_id',
                        'as': 'article'
                    }
                },
                {'$unwind': '$article'},
                {'$match': {'article.company_name': company_name}},
                {'$sort': {'created_at': -1}},
                {'$limit': limit}
            ]
            
            result = list(self.collection.aggregate(pipeline))
            
            analyses = []
            for data in result:
                data['_id'] = str(data['_id'])
                analyses.append(SentimentAnalysis.from_dict(data))
            
            return analyses
        except Exception as e:
            raise Exception(f"Failed to get sentiment analyses for company: {e}")
    
    def get_sentiment_distribution(self, company_name: str = None) -> Dict[str, int]:
        """Get sentiment distribution"""
        try:
            match_filter = {}
            if company_name:
                # Join with articles to filter by company
                pipeline = [
                    {
                        '$lookup': {
                            'from': 'articles',
                            'localField': 'article_id',
                            'foreignField': '_id',
                            'as': 'article'
                        }
                    },
                    {'$unwind': '$article'},
                    {'$match': {'article.company_name': company_name}},
                    {
                        '$group': {
                            '_id': '$sentiment',
                            'count': {'$sum': 1}
                        }
                    }
                ]
            else:
                pipeline = [
                    {
                        '$group': {
                            '_id': '$sentiment',
                            'count': {'$sum': 1}
                        }
                    }
                ]
            
            result = list(self.collection.aggregate(pipeline))
            
            distribution = {'positive': 0, 'negative': 0, 'neutral': 0}
            for item in result:
                distribution[item['_id']] = item['count']
            
            return distribution
        except Exception as e:
            raise Exception(f"Failed to get sentiment distribution: {e}")
    
    def get_sentiment_trends(self, company_name: str = None, days: int = 30) -> List[Dict[str, Any]]:
        """Get sentiment trends over time"""
        try:
            from datetime import timedelta
            
            start_date = datetime.utcnow() - timedelta(days=days)
            
            # Join with articles to filter by company and date
            pipeline = [
                {
                    '$lookup': {
                        'from': 'articles',
                        'localField': 'article_id',
                        'foreignField': '_id',
                        'as': 'article'
                    }
                },
                {'$unwind': '$article'},
                {'$match': {'article.published_at': {'$gte': start_date}}}
            ]
            
            if company_name:
                pipeline.append({'$match': {'article.company_name': company_name}})
            
            pipeline.extend([
                {
                    '$group': {
                        '_id': {
                            'date': {'$dateToString': {'format': '%Y-%m-%d', 'date': '$article.published_at'}},
                            'sentiment': '$sentiment'
                        },
                        'count': {'$sum': 1},
                        'avg_confidence': {'$avg': '$confidence'},
                        'avg_score': {'$avg': '$sentiment_score'}
                    }
                },
                {'$sort': {'_id.date': 1}}
            ])
            
            result = list(self.collection.aggregate(pipeline))
            
            trends = []
            for item in result:
                trends.append({
                    'date': item['_id']['date'],
                    'sentiment': item['_id']['sentiment'],
                    'count': item['count'],
                    'avg_confidence': item['avg_confidence'],
                    'avg_score': item['avg_score']
                })
            
            return trends
        except Exception as e:
            raise Exception(f"Failed to get sentiment trends: {e}")
    
    def get_top_keywords(self, sentiment: str = None, limit: int = 20) -> Dict[str, int]:
        """Get top keywords by sentiment"""
        try:
            match_filter = {}
            if sentiment:
                match_filter['sentiment'] = sentiment
            
            pipeline = [
                {'$match': match_filter},
                {'$project': {
                    'all_keywords': {
                        '$concatArrays': [
                            '$positive_keywords',
                            '$negative_keywords',
                            '$neutral_keywords'
                        ]
                    }
                }},
                {'$unwind': '$all_keywords'},
                {
                    '$group': {
                        '_id': '$all_keywords',
                        'count': {'$sum': 1}
                    }
                },
                {'$sort': {'count': -1}},
                {'$limit': limit}
            ]
            
            result = list(self.collection.aggregate(pipeline))
            return {item['_id']: item['count'] for item in result}
        except Exception as e:
            raise Exception(f"Failed to get top keywords: {e}")
    
    def get_emotion_distribution(self, company_name: str = None) -> Dict[str, float]:
        """Get emotion distribution"""
        try:
            match_filter = {}
            if company_name:
                # Join with articles to filter by company
                pipeline = [
                    {
                        '$lookup': {
                            'from': 'articles',
                            'localField': 'article_id',
                            'foreignField': '_id',
                            'as': 'article'
                        }
                    },
                    {'$unwind': '$article'},
                    {'$match': {'article.company_name': company_name}}
                ]
            else:
                pipeline = []
            
            pipeline.extend([
                {'$match': {'emotion_scores': {'$ne': {}}}},
                {
                    '$group': {
                        '_id': None,
                        'joy': {'$avg': '$emotion_scores.joy'},
                        'anger': {'$avg': '$emotion_scores.anger'},
                        'fear': {'$avg': '$emotion_scores.fear'},
                        'sadness': {'$avg': '$emotion_scores.sadness'},
                        'surprise': {'$avg': '$emotion_scores.surprise'},
                        'disgust': {'$avg': '$emotion_scores.disgust'}
                    }
                }
            ])
            
            result = list(self.collection.aggregate(pipeline))
            
            if result:
                emotions = result[0]
                # Remove _id field
                emotions.pop('_id', None)
                return emotions
            
            return {}
        except Exception as e:
            raise Exception(f"Failed to get emotion distribution: {e}")
    
    def get_statistics(self, company_name: str = None) -> Dict[str, Any]:
        """Get sentiment analysis statistics"""
        try:
            match_filter = {}
            if company_name:
                # Join with articles to filter by company
                pipeline = [
                    {
                        '$lookup': {
                            'from': 'articles',
                            'localField': 'article_id',
                            'foreignField': '_id',
                            'as': 'article'
                        }
                    },
                    {'$unwind': '$article'},
                    {'$match': {'article.company_name': company_name}}
                ]
            else:
                pipeline = []
            
            pipeline.extend([
                {
                    '$group': {
                        '_id': None,
                        'total_analyses': {'$sum': 1},
                        'avg_confidence': {'$avg': '$confidence'},
                        'avg_sentiment_score': {'$avg': '$sentiment_score'},
                        'avg_processing_time': {'$avg': '$processing_time'},
                        'methods': {'$addToSet': '$analysis_method'}
                    }
                }
            ])
            
            result = list(self.collection.aggregate(pipeline))
            
            if result:
                stats = result[0]
                stats['method_count'] = len(stats['methods'])
                return stats
            
            return {
                'total_analyses': 0,
                'avg_confidence': 0,
                'avg_sentiment_score': 0,
                'avg_processing_time': 0,
                'method_count': 0
            }
        except Exception as e:
            raise Exception(f"Failed to get statistics: {e}")
    
    def delete(self, article_id: str) -> bool:
        """Delete sentiment analysis by article ID"""
        try:
            result = self.collection.delete_one({'article_id': article_id})
            return result.deleted_count > 0
        except Exception as e:
            raise Exception(f"Failed to delete sentiment analysis: {e}")
    
    def bulk_create(self, sentiments: List[SentimentAnalysis]) -> List[str]:
        """Create multiple sentiment analyses at once"""
        try:
            # Convert to dictionaries
            sentiments_data = [sentiment.to_dict() for sentiment in sentiments]
            
            # Insert multiple documents
            result = self.collection.insert_many(sentiments_data)
            return [str(oid) for oid in result.inserted_ids]
        except Exception as e:
            raise Exception(f"Failed to bulk create sentiment analyses: {e}")

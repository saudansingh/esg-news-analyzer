"""
Article Model
MongoDB document schema for news articles
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
import json


@dataclass
class Article:
    """Article data model"""
    
    title: str
    description: str
    content: str
    source: str
    author: Optional[str] = None
    published_at: datetime = None
    url: Optional[str] = None
    image_url: Optional[str] = None
    company_name: str = None
    tags: List[str] = None
    language: str = 'en'
    word_count: Optional[int] = None
    created_at: datetime = None
    
    def __post_init__(self):
        if self.published_at is None:
            self.published_at = datetime.utcnow()
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.tags is None:
            self.tags = []
        if self.word_count is None and self.content:
            self.word_count = len(self.content.split())
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for MongoDB storage"""
        return {
            'title': self.title,
            'description': self.description,
            'content': self.content,
            'source': self.source,
            'author': self.author,
            'published_at': self.published_at,
            'url': self.url,
            'image_url': self.image_url,
            'company_name': self.company_name,
            'tags': self.tags,
            'language': self.language,
            'word_count': self.word_count,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Article':
        """Create Article instance from dictionary"""
        # Handle datetime conversion
        if 'published_at' in data and isinstance(data['published_at'], str):
            data['published_at'] = datetime.fromisoformat(data['published_at'].replace('Z', '+00:00'))
        if 'created_at' in data and isinstance(data['created_at'], str):
            data['created_at'] = datetime.fromisoformat(data['created_at'].replace('Z', '+00:00'))
        
        return cls(**data)
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), default=str)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'Article':
        """Create Article instance from JSON string"""
        data = json.loads(json_str)
        return cls.from_dict(data)


class ArticleModel:
    """Article model for database operations"""
    
    def __init__(self, db):
        self.db = db
        self.collection = db.articles
    
    def create(self, article: Article) -> str:
        """Create a new article"""
        try:
            # Check for duplicate articles (same title and source)
            existing = self.collection.find_one({
                'title': article.title,
                'source': article.source
            })
            if existing:
                raise ValueError(f"Article '{article.title}' from {article.source} already exists")
            
            # Insert new article
            result = self.collection.insert_one(article.to_dict())
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Failed to create article: {e}")
    
    def get_by_id(self, article_id: str) -> Optional[Article]:
        """Get article by ID"""
        try:
            data = self.collection.find_one({'_id': article_id})
            if data:
                data['_id'] = str(data['_id'])
                return Article.from_dict(data)
            return None
        except Exception as e:
            raise Exception(f"Failed to get article: {e}")
    
    def get_by_company(self, company_name: str, limit: int = 50, skip: int = 0) -> List[Article]:
        """Get articles for a specific company"""
        try:
            cursor = self.collection.find({
                'company_name': company_name
            }).sort('published_at', -1).skip(skip).limit(limit)
            
            articles = []
            for data in cursor:
                data['_id'] = str(data['_id'])
                articles.append(Article.from_dict(data))
            
            return articles
        except Exception as e:
            raise Exception(f"Failed to get articles for company: {e}")
    
    def search(self, query: str, company_name: str = None, limit: int = 20) -> List[Article]:
        """Search articles by query and optionally company"""
        try:
            # Create search filter
            filter_dict = {
                '$or': [
                    {'title': {'$regex': query, '$options': 'i'}},
                    {'description': {'$regex': query, '$options': 'i'}},
                    {'content': {'$regex': query, '$options': 'i'}}
                ]
            }
            
            # Add company filter if specified
            if company_name:
                filter_dict['company_name'] = company_name
            
            cursor = self.collection.find(filter_dict).sort('published_at', -1).limit(limit)
            
            articles = []
            for data in cursor:
                data['_id'] = str(data['_id'])
                articles.append(Article.from_dict(data))
            
            return articles
        except Exception as e:
            raise Exception(f"Failed to search articles: {e}")
    
    def get_by_date_range(self, start_date: datetime, end_date: datetime, 
                         company_name: str = None, limit: int = 100) -> List[Article]:
        """Get articles within a date range"""
        try:
            filter_dict = {
                'published_at': {
                    '$gte': start_date,
                    '$lte': end_date
                }
            }
            
            if company_name:
                filter_dict['company_name'] = company_name
            
            cursor = self.collection.find(filter_dict).sort('published_at', -1).limit(limit)
            
            articles = []
            for data in cursor:
                data['_id'] = str(data['_id'])
                articles.append(Article.from_dict(data))
            
            return articles
        except Exception as e:
            raise Exception(f"Failed to get articles by date range: {e}")
    
    def get_by_source(self, source: str, limit: int = 50) -> List[Article]:
        """Get articles from a specific source"""
        try:
            cursor = self.collection.find({
                'source': source
            }).sort('published_at', -1).limit(limit)
            
            articles = []
            for data in cursor:
                data['_id'] = str(data['_id'])
                articles.append(Article.from_dict(data))
            
            return articles
        except Exception as e:
            raise Exception(f"Failed to get articles by source: {e}")
    
    def update(self, article_id: str, updates: Dict[str, Any]) -> bool:
        """Update article information"""
        try:
            result = self.collection.update_one(
                {'_id': article_id},
                {'$set': updates}
            )
            
            return result.modified_count > 0
        except Exception as e:
            raise Exception(f"Failed to update article: {e}")
    
    def delete(self, article_id: str) -> bool:
        """Delete an article"""
        try:
            result = self.collection.delete_one({'_id': article_id})
            return result.deleted_count > 0
        except Exception as e:
            raise Exception(f"Failed to delete article: {e}")
    
    def get_statistics(self, company_name: str = None) -> Dict[str, Any]:
        """Get article statistics"""
        try:
            # Base match filter
            match_filter = {}
            if company_name:
                match_filter['company_name'] = company_name
            
            pipeline = [
                {'$match': match_filter},
                {
                    '$group': {
                        '_id': None,
                        'total_articles': {'$sum': 1},
                        'avg_word_count': {'$avg': '$word_count'},
                        'sources': {'$addToSet': '$source'},
                        'languages': {'$addToSet': '$language'},
                        'earliest_date': {'$min': '$published_at'},
                        'latest_date': {'$max': '$published_at'}
                    }
                }
            ]
            
            result = list(self.collection.aggregate(pipeline))
            if result:
                stats = result[0]
                stats['source_count'] = len(stats['sources'])
                stats['language_count'] = len(stats['languages'])
                return stats
            
            return {
                'total_articles': 0,
                'avg_word_count': 0,
                'source_count': 0,
                'language_count': 0,
                'earliest_date': None,
                'latest_date': None
            }
        except Exception as e:
            raise Exception(f"Failed to get statistics: {e}")
    
    def get_trending_topics(self, company_name: str = None, limit: int = 10) -> List[Dict[str, Any]]:
        """Get trending topics from article tags"""
        try:
            match_filter = {}
            if company_name:
                match_filter['company_name'] = company_name
            
            pipeline = [
                {'$match': match_filter},
                {'$unwind': '$tags'},
                {
                    '$group': {
                        '_id': '$tags',
                        'count': {'$sum': 1}
                    }
                },
                {'$sort': {'count': -1}},
                {'$limit': limit}
            ]
            
            result = list(self.collection.aggregate(pipeline))
            return [{'topic': item['_id'], 'count': item['count']} for item in result]
        except Exception as e:
            raise Exception(f"Failed to get trending topics: {e}")
    
    def bulk_create(self, articles: List[Article]) -> List[str]:
        """Create multiple articles at once"""
        try:
            # Convert articles to dictionaries
            articles_data = [article.to_dict() for article in articles]
            
            # Insert multiple documents
            result = self.collection.insert_many(articles_data)
            return [str(oid) for oid in result.inserted_ids]
        except Exception as e:
            raise Exception(f"Failed to bulk create articles: {e}")
    
    def get_recent_articles(self, hours: int = 24, limit: int = 20) -> List[Article]:
        """Get articles from the last N hours"""
        try:
            from datetime import timedelta
            
            start_time = datetime.utcnow() - timedelta(hours=hours)
            
            cursor = self.collection.find({
                'published_at': {'$gte': start_time}
            }).sort('published_at', -1).limit(limit)
            
            articles = []
            for data in cursor:
                data['_id'] = str(data['_id'])
                articles.append(Article.from_dict(data))
            
            return articles
        except Exception as e:
            raise Exception(f"Failed to get recent articles: {e}")

"""
ESG Category Model
MongoDB document schema for ESG categorization results
"""

from datetime import datetime
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
import json


@dataclass
class ESGCategory:
    """ESG category data model"""
    
    article_id: str
    category: str  # 'environmental', 'social', 'governance'
    confidence: float  # 0.0 to 1.0
    classification_method: str  # 'openai', 'huggingface', 'zero_shot'
    subcategories: List[str] = None  # e.g., ['climate_change', 'carbon_emissions']
    key_topics: List[str] = None  # e.g., ['renewable_energy', 'sustainability']
    category_scores: Dict[str, float] = None  # scores for each ESG category
    reasoning: str = None  # AI reasoning for classification
    processing_time: float = None  # in seconds
    created_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.subcategories is None:
            self.subcategories = []
        if self.key_topics is None:
            self.key_topics = []
        if self.category_scores is None:
            self.category_scores = {}
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for MongoDB storage"""
        return {
            'article_id': self.article_id,
            'category': self.category,
            'confidence': self.confidence,
            'classification_method': self.classification_method,
            'subcategories': self.subcategories,
            'key_topics': self.key_topics,
            'category_scores': self.category_scores,
            'reasoning': self.reasoning,
            'processing_time': self.processing_time,
            'created_at': self.created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ESGCategory':
        """Create ESGCategory instance from dictionary"""
        # Handle datetime conversion
        if 'created_at' in data and isinstance(data['created_at'], str):
            data['created_at'] = datetime.fromisoformat(data['created_at'].replace('Z', '+00:00'))
        
        return cls(**data)
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), default=str)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'ESGCategory':
        """Create ESGCategory instance from JSON string"""
        data = json.loads(json_str)
        return cls.from_dict(data)


class ESGCategoryModel:
    """ESG category model for database operations"""
    
    def __init__(self, db):
        self.db = db
        self.collection = db.esg_categories
    
    def create(self, esg_category: ESGCategory) -> str:
        """Create a new ESG category"""
        try:
            # Check if ESG category already exists for this article
            existing = self.collection.find_one({'article_id': esg_category.article_id})
            if existing:
                # Update existing category
                self.collection.update_one(
                    {'article_id': esg_category.article_id},
                    {'$set': esg_category.to_dict()}
                )
                return str(existing['_id'])
            
            # Insert new ESG category
            result = self.collection.insert_one(esg_category.to_dict())
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Failed to create ESG category: {e}")
    
    def get_by_article_id(self, article_id: str) -> Optional[ESGCategory]:
        """Get ESG category by article ID"""
        try:
            data = self.collection.find_one({'article_id': article_id})
            if data:
                data['_id'] = str(data['_id'])
                return ESGCategory.from_dict(data)
            return None
        except Exception as e:
            raise Exception(f"Failed to get ESG category: {e}")
    
    def get_by_category(self, category: str, limit: int = 50) -> List[ESGCategory]:
        """Get ESG categories by category type"""
        try:
            cursor = self.collection.find({
                'category': category
            }).sort('created_at', -1).limit(limit)
            
            categories = []
            for data in cursor:
                data['_id'] = str(data['_id'])
                categories.append(ESGCategory.from_dict(data))
            
            return categories
        except Exception as e:
            raise Exception(f"Failed to get ESG categories: {e}")
    
    def get_by_company(self, company_name: str, limit: int = 100) -> List[ESGCategory]:
        """Get ESG categories for articles of a specific company"""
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
            
            categories = []
            for data in result:
                data['_id'] = str(data['_id'])
                categories.append(ESGCategory.from_dict(data))
            
            return categories
        except Exception as e:
            raise Exception(f"Failed to get ESG categories for company: {e}")
    
    def get_esg_distribution(self, company_name: str = None) -> Dict[str, int]:
        """Get ESG category distribution"""
        try:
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
                            '_id': '$category',
                            'count': {'$sum': 1}
                        }
                    }
                ]
            else:
                pipeline = [
                    {
                        '$group': {
                            '_id': '$category',
                            'count': {'$sum': 1}
                        }
                    }
                ]
            
            result = list(self.collection.aggregate(pipeline))
            
            distribution = {'environmental': 0, 'social': 0, 'governance': 0}
            for item in result:
                distribution[item['_id']] = item['count']
            
            return distribution
        except Exception as e:
            raise Exception(f"Failed to get ESG distribution: {e}")
    
    def get_esg_trends(self, company_name: str = None, days: int = 30) -> List[Dict[str, Any]]:
        """Get ESG category trends over time"""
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
                            'category': '$category'
                        },
                        'count': {'$sum': 1},
                        'avg_confidence': {'$avg': '$confidence'}
                    }
                },
                {'$sort': {'_id.date': 1}}
            ])
            
            result = list(self.collection.aggregate(pipeline))
            
            trends = []
            for item in result:
                trends.append({
                    'date': item['_id']['date'],
                    'category': item['_id']['category'],
                    'count': item['count'],
                    'avg_confidence': item['avg_confidence']
                })
            
            return trends
        except Exception as e:
            raise Exception(f"Failed to get ESG trends: {e}")
    
    def get_top_subcategories(self, category: str = None, limit: int = 20) -> Dict[str, int]:
        """Get top subcategories"""
        try:
            match_filter = {}
            if category:
                match_filter['category'] = category
            
            pipeline = [
                {'$match': match_filter},
                {'$unwind': '$subcategories'},
                {
                    '$group': {
                        '_id': '$subcategories',
                        'count': {'$sum': 1}
                    }
                },
                {'$sort': {'count': -1}},
                {'$limit': limit}
            ]
            
            result = list(self.collection.aggregate(pipeline))
            return {item['_id']: item['count'] for item in result}
        except Exception as e:
            raise Exception(f"Failed to get top subcategories: {e}")
    
    def get_top_topics(self, category: str = None, limit: int = 20) -> Dict[str, int]:
        """Get top key topics"""
        try:
            match_filter = {}
            if category:
                match_filter['category'] = category
            
            pipeline = [
                {'$match': match_filter},
                {'$unwind': '$key_topics'},
                {
                    '$group': {
                        '_id': '$key_topics',
                        'count': {'$sum': 1}
                    }
                },
                {'$sort': {'count': -1}},
                {'$limit': limit}
            ]
            
            result = list(self.collection.aggregate(pipeline))
            return {item['_id']: item['count'] for item in result}
        except Exception as e:
            raise Exception(f"Failed to get top topics: {e}")
    
    def get_category_scores_distribution(self, company_name: str = None) -> Dict[str, Dict[str, float]]:
        """Get average category scores distribution"""
        try:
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
                    {'$match': {'category_scores': {'$ne': {}}}},
                    {
                        '$group': {
                            '_id': None,
                            'avg_environmental_score': {'$avg': '$category_scores.environmental'},
                            'avg_social_score': {'$avg': '$category_scores.social'},
                            'avg_governance_score': {'$avg': '$category_scores.governance'}
                        }
                    }
                ]
            else:
                pipeline = [
                    {'$match': {'category_scores': {'$ne': {}}}},
                    {
                        '$group': {
                            '_id': None,
                            'avg_environmental_score': {'$avg': '$category_scores.environmental'},
                            'avg_social_score': {'$avg': '$category_scores.social'},
                            'avg_governance_score': {'$avg': '$category_scores.governance'}
                        }
                    }
                ]
            
            result = list(self.collection.aggregate(pipeline))
            
            if result:
                scores = result[0]
                scores.pop('_id', None)
                return scores
            
            return {
                'avg_environmental_score': 0,
                'avg_social_score': 0,
                'avg_governance_score': 0
            }
        except Exception as e:
            raise Exception(f"Failed to get category scores distribution: {e}")
    
    def get_statistics(self, company_name: str = None) -> Dict[str, Any]:
        """Get ESG category statistics"""
        try:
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
                        'total_categories': {'$sum': 1},
                        'avg_confidence': {'$avg': '$confidence'},
                        'avg_processing_time': {'$avg': '$processing_time'},
                        'methods': {'$addToSet': '$classification_method'},
                        'categories': {'$addToSet': '$category'}
                    }
                }
            ])
            
            result = list(self.collection.aggregate(pipeline))
            
            if result:
                stats = result[0]
                stats['method_count'] = len(stats['methods'])
                stats['category_count'] = len(stats['categories'])
                return stats
            
            return {
                'total_categories': 0,
                'avg_confidence': 0,
                'avg_processing_time': 0,
                'method_count': 0,
                'category_count': 0
            }
        except Exception as e:
            raise Exception(f"Failed to get statistics: {e}")
    
    def delete(self, article_id: str) -> bool:
        """Delete ESG category by article ID"""
        try:
            result = self.collection.delete_one({'article_id': article_id})
            return result.deleted_count > 0
        except Exception as e:
            raise Exception(f"Failed to delete ESG category: {e}")
    
    def bulk_create(self, esg_categories: List[ESGCategory]) -> List[str]:
        """Create multiple ESG categories at once"""
        try:
            # Convert to dictionaries
            categories_data = [category.to_dict() for category in esg_categories]
            
            # Insert multiple documents
            result = self.collection.insert_many(categories_data)
            return [str(oid) for oid in result.inserted_ids]
        except Exception as e:
            raise Exception(f"Failed to bulk create ESG categories: {e}")


# ESG category definitions and subcategories
ESG_DEFINITIONS = {
    'environmental': {
        'description': 'Environmental factors related to climate change, resource use, pollution, and environmental stewardship',
        'subcategories': [
            'climate_change',
            'carbon_emissions',
            'renewable_energy',
            'energy_efficiency',
            'water_management',
            'waste_management',
            'pollution_prevention',
            'biodiversity',
            'sustainable_sourcing',
            'environmental_compliance'
        ],
        'keywords': [
            'climate', 'carbon', 'emissions', 'renewable', 'energy', 'water', 'waste',
            'pollution', 'sustainability', 'environment', 'green', 'eco', 'conservation',
            'recycling', 'carbon_footprint', 'solar', 'wind', 'clean energy'
        ]
    },
    'social': {
        'description': 'Social factors related to human rights, labor practices, community relations, and health & safety',
        'subcategories': [
            'human_rights',
            'labor_practices',
            'employee_relations',
            'diversity_inclusion',
            'health_safety',
            'community_engagement',
            'customer_satisfaction',
            'product_safety',
            'supply_chain_labor',
            'social_impact'
        ],
        'keywords': [
            'employees', 'workers', 'labor', 'human rights', 'diversity', 'inclusion',
            'community', 'health', 'safety', 'welfare', 'social', 'people', 'workplace',
            'equality', 'discrimination', 'harassment', 'training', 'development'
        ]
    },
    'governance': {
        'description': 'Governance factors related to corporate ethics, compliance, board structure, and transparency',
        'subcategories': [
            'board_structure',
            'executive_compensation',
            'business_ethics',
            'corporate_compliance',
            'shareholder_rights',
            'transparency',
            'risk_management',
            'anti_corruption',
            'data_privacy',
            'corporate_culture'
        ],
        'keywords': [
            'governance', 'board', 'ethics', 'compliance', 'corruption', 'transparency',
            'shareholders', 'executive', 'management', 'risk', 'audit', 'accountability',
            'leadership', 'integrity', 'policies', 'regulations', 'legal'
        ]
    }
}

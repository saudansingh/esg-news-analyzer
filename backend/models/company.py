"""
Company Model
MongoDB document schema for company information
"""

from datetime import datetime
from typing import List, Optional, Dict, Any
from dataclasses import dataclass
import json


@dataclass
class Company:
    """Company data model"""
    
    name: str
    ticker: Optional[str] = None
    sector: Optional[str] = None
    industry: Optional[str] = None
    description: Optional[str] = None
    country: Optional[str] = None
    website: Optional[str] = None
    founded_year: Optional[int] = None
    employee_count: Optional[int] = None
    market_cap: Optional[float] = None
    esg_score: Optional[float] = None
    created_at: datetime = None
    updated_at: datetime = None
    
    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        self.updated_at = datetime.utcnow()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for MongoDB storage"""
        return {
            'name': self.name,
            'ticker': self.ticker,
            'sector': self.sector,
            'industry': self.industry,
            'description': self.description,
            'country': self.country,
            'website': self.website,
            'founded_year': self.founded_year,
            'employee_count': self.employee_count,
            'market_cap': self.market_cap,
            'esg_score': self.esg_score,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Company':
        """Create Company instance from dictionary"""
        # Handle datetime conversion
        if 'created_at' in data and isinstance(data['created_at'], str):
            data['created_at'] = datetime.fromisoformat(data['created_at'].replace('Z', '+00:00'))
        if 'updated_at' in data and isinstance(data['updated_at'], str):
            data['updated_at'] = datetime.fromisoformat(data['updated_at'].replace('Z', '+00:00'))
        
        return cls(**data)
    
    def to_json(self) -> str:
        """Convert to JSON string"""
        return json.dumps(self.to_dict(), default=str)
    
    @classmethod
    def from_json(cls, json_str: str) -> 'Company':
        """Create Company instance from JSON string"""
        data = json.loads(json_str)
        return cls.from_dict(data)


class CompanyModel:
    """Company model for database operations"""
    
    def __init__(self, db):
        self.db = db
        self.collection = db.companies
    
    def create(self, company: Company) -> str:
        """Create a new company"""
        try:
            # Check if company already exists
            existing = self.collection.find_one({'name': company.name})
            if existing:
                raise ValueError(f"Company '{company.name}' already exists")
            
            # Insert new company
            result = self.collection.insert_one(company.to_dict())
            return str(result.inserted_id)
        except Exception as e:
            raise Exception(f"Failed to create company: {e}")
    
    def get_by_id(self, company_id: str) -> Optional[Company]:
        """Get company by ID"""
        try:
            data = self.collection.find_one({'_id': company_id})
            if data:
                data['_id'] = str(data['_id'])  # Convert ObjectId to string
                return Company.from_dict(data)
            return None
        except Exception as e:
            raise Exception(f"Failed to get company: {e}")
    
    def get_by_name(self, name: str) -> Optional[Company]:
        """Get company by name"""
        try:
            data = self.collection.find_one({'name': {'$regex': name, '$options': 'i'}})
            if data:
                data['_id'] = str(data['_id'])
                return Company.from_dict(data)
            return None
        except Exception as e:
            raise Exception(f"Failed to get company: {e}")
    
    def search(self, query: str, limit: int = 10) -> List[Company]:
        """Search companies by name or ticker"""
        try:
            # Create search regex pattern
            pattern = {'$regex': query, '$options': 'i'}
            
            # Search in name and ticker fields
            cursor = self.collection.find({
                '$or': [
                    {'name': pattern},
                    {'ticker': pattern}
                ]
            }).limit(limit)
            
            companies = []
            for data in cursor:
                data['_id'] = str(data['_id'])
                companies.append(Company.from_dict(data))
            
            return companies
        except Exception as e:
            raise Exception(f"Failed to search companies: {e}")
    
    def get_all(self, limit: int = 100, skip: int = 0) -> List[Company]:
        """Get all companies with pagination"""
        try:
            cursor = self.collection.find({}).sort('name', 1).skip(skip).limit(limit)
            
            companies = []
            for data in cursor:
                data['_id'] = str(data['_id'])
                companies.append(Company.from_dict(data))
            
            return companies
        except Exception as e:
            raise Exception(f"Failed to get companies: {e}")
    
    def update(self, company_id: str, updates: Dict[str, Any]) -> bool:
        """Update company information"""
        try:
            # Add updated_at timestamp
            updates['updated_at'] = datetime.utcnow()
            
            result = self.collection.update_one(
                {'_id': company_id},
                {'$set': updates}
            )
            
            return result.modified_count > 0
        except Exception as e:
            raise Exception(f"Failed to update company: {e}")
    
    def delete(self, company_id: str) -> bool:
        """Delete a company"""
        try:
            result = self.collection.delete_one({'_id': company_id})
            return result.deleted_count > 0
        except Exception as e:
            raise Exception(f"Failed to delete company: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get company statistics"""
        try:
            pipeline = [
                {
                    '$group': {
                        '_id': None,
                        'total_companies': {'$sum': 1},
                        'avg_esg_score': {'$avg': '$esg_score'},
                        'sectors': {'$addToSet': '$sector'},
                        'countries': {'$addToSet': '$country'}
                    }
                }
            ]
            
            result = list(self.collection.aggregate(pipeline))
            if result:
                stats = result[0]
                stats['sector_count'] = len([s for s in stats['sectors'] if s])
                stats['country_count'] = len([c for c in stats['countries'] if c])
                return stats
            
            return {
                'total_companies': 0,
                'avg_esg_score': 0,
                'sector_count': 0,
                'country_count': 0
            }
        except Exception as e:
            raise Exception(f"Failed to get statistics: {e}")


# Predefined company data for demo purposes
DEMO_COMPANIES = [
    {
        'name': 'Tesla',
        'ticker': 'TSLA',
        'sector': 'Consumer Discretionary',
        'industry': 'Automotive',
        'description': 'Tesla, Inc. designs, develops, manufactures, and sells electric vehicles, energy generation products, and battery storage products.',
        'country': 'United States',
        'website': 'https://www.tesla.com',
        'founded_year': 2003,
        'employee_count': 127000,
        'market_cap': 800000000000,
        'esg_score': 75.2
    },
    {
        'name': 'Amazon',
        'ticker': 'AMZN',
        'sector': 'Consumer Discretionary',
        'industry': 'Internet Retail',
        'description': 'Amazon.com, Inc. engages in the retail sale of consumer products and subscriptions through online and physical stores.',
        'country': 'United States',
        'website': 'https://www.amazon.com',
        'founded_year': 1994,
        'employee_count': 1520000,
        'market_cap': 1500000000000,
        'esg_score': 68.5
    },
    {
        'name': 'Microsoft',
        'ticker': 'MSFT',
        'sector': 'Information Technology',
        'industry': 'Software',
        'description': 'Microsoft Corporation develops, manufactures, licenses, and supports software products and services.',
        'country': 'United States',
        'website': 'https://www.microsoft.com',
        'founded_year': 1975,
        'employee_count': 221000,
        'market_cap': 2500000000000,
        'esg_score': 82.1
    },
    {
        'name': 'BP',
        'ticker': 'BP',
        'sector': 'Energy',
        'industry': 'Oil & Gas',
        'description': 'BP p.l.c. engages in the energy business worldwide. It operates through Gas & Low Carbon Energy, Oil Production & Operations, and Products & Services segments.',
        'country': 'United Kingdom',
        'website': 'https://www.bp.com',
        'founded_year': 1909,
        'employee_count': 73000,
        'market_cap': 120000000000,
        'esg_score': 45.8
    },
    {
        'name': 'Nike',
        'ticker': 'NKE',
        'sector': 'Consumer Discretionary',
        'industry': 'Apparel & Accessories',
        'description': 'Nike, Inc. designs, develops, and markets footwear, apparel, equipment, and accessories worldwide.',
        'country': 'United States',
        'website': 'https://www.nike.com',
        'founded_year': 1964,
        'employee_count': 83000,
        'market_cap': 180000000000,
        'esg_score': 71.3
    }
]

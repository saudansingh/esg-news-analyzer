"""
AI Service
Handles AI-powered sentiment analysis and ESG categorization
"""

import os
import openai
import logging
import time
from datetime import datetime
from typing import Dict, Any, List, Optional, Tuple
import json
import re
from textblob import TextBlob

# Hugging Face imports (optional)
try:
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    from transformers import ZeroShotClassifier
    HUGGINGFACE_AVAILABLE = True
except ImportError:
    HUGGINGFACE_AVAILABLE = False

logger = logging.getLogger(__name__)


class AIService:
    """Service for AI-powered text analysis"""
    
    def __init__(self):
        self.openai_api_key = os.getenv('OPENAI_API_KEY')
        self.sentiment_method = os.getenv('SENTIMENT_MODEL', 'openai')
        self.esg_method = os.getenv('ESG_CLASSIFICATION_MODEL', 'huggingface')
        
        # Initialize OpenAI
        if self.openai_api_key:
            openai.api_key = self.openai_api_key
        
        # Initialize Hugging Face models (if available)
        self.sentiment_pipeline = None
        self.zero_shot_classifier = None
        
        if HUGGINGFACE_AVAILABLE and self.esg_method == 'huggingface':
            try:
                self._initialize_huggingface_models()
            except Exception as e:
                logger.warning(f"Failed to initialize Hugging Face models: {e}")
    
    def _initialize_huggingface_models(self):
        """Initialize Hugging Face models"""
        try:
            # Sentiment analysis pipeline
            self.sentiment_pipeline = pipeline(
                "sentiment-analysis",
                model="distilbert-base-uncased-finetuned-sst-2-english",
                device=-1  # Use CPU
            )
            
            # Zero-shot classification for ESG
            self.zero_shot_classifier = pipeline(
                "zero-shot-classification",
                model="facebook/bart-large-mnli",
                device=-1  # Use CPU
            )
            
            logger.info("Hugging Face models initialized successfully")
        except Exception as e:
            logger.error(f"Error initializing Hugging Face models: {e}")
            raise
    
    def analyze_sentiment_openai(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment using OpenAI GPT"""
        if not self.openai_api_key:
            raise ValueError("OpenAI API key not configured")
        
        try:
            prompt = f"""
            Analyze the sentiment of the following text and provide a detailed analysis.

            Text: {text[:1000]}

            Please provide:
            1. Overall sentiment (positive, negative, or neutral)
            2. Confidence score (0.0 to 1.0)
            3. Sentiment score (-1.0 to 1.0, where -1 is very negative, 0 is neutral, 1 is very positive)
            4. Key positive keywords/phrases
            5. Key negative keywords/phrases
            6. Emotion analysis (joy, anger, fear, sadness, surprise, disgust) with scores

            Format your response as JSON:
            {{
                "sentiment": "positive/negative/neutral",
                "confidence": 0.95,
                "sentiment_score": 0.75,
                "positive_keywords": ["keyword1", "keyword2"],
                "negative_keywords": ["keyword1", "keyword2"],
                "emotion_scores": {{
                    "joy": 0.8,
                    "anger": 0.1,
                    "fear": 0.05,
                    "sadness": 0.05,
                    "surprise": 0.0,
                    "disgust": 0.0
                }}
            }}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a sentiment analysis expert. Provide accurate, detailed sentiment analysis in JSON format."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result
            else:
                # Fallback parsing
                return self._parse_sentiment_fallback(result_text)
        
        except Exception as e:
            logger.error(f"OpenAI sentiment analysis failed: {e}")
            return self._get_fallback_sentiment(text)
    
    def analyze_sentiment_huggingface(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment using Hugging Face"""
        if not self.sentiment_pipeline:
            logger.warning("Hugging Face sentiment pipeline not available, using fallback")
            return self._get_fallback_sentiment(text)
        
        try:
            # Truncate text if too long
            max_length = 512
            if len(text) > max_length:
                text = text[:max_length]
            
            result = self.sentiment_pipeline(text)[0]
            
            # Convert to our format
            label = result['label'].lower()
            confidence = result['score']
            
            # Map to our sentiment format
            if label == 'positive':
                sentiment = 'positive'
                sentiment_score = confidence
            elif label == 'negative':
                sentiment = 'negative'
                sentiment_score = -confidence
            else:
                sentiment = 'neutral'
                sentiment_score = 0.0
            
            # Extract keywords using TextBlob
            blob = TextBlob(text)
            positive_keywords = []
            negative_keywords = []
            
            # Simple keyword extraction
            words = text.lower().split()
            positive_words = ['good', 'great', 'excellent', 'amazing', 'wonderful', 'fantastic', 'positive', 'success', 'growth', 'opportunity']
            negative_words = ['bad', 'terrible', 'awful', 'horrible', 'negative', 'failure', 'decline', 'risk', 'concern', 'problem']
            
            for word in set(words):
                if word in positive_words:
                    positive_keywords.append(word)
                elif word in negative_words:
                    negative_keywords.append(word)
            
            return {
                'sentiment': sentiment,
                'confidence': confidence,
                'sentiment_score': sentiment_score,
                'positive_keywords': positive_keywords,
                'negative_keywords': negative_keywords,
                'emotion_scores': {}
            }
        
        except Exception as e:
            logger.error(f"Hugging Face sentiment analysis failed: {e}")
            return self._get_fallback_sentiment(text)
    
    def analyze_sentiment(self, text: str) -> Dict[str, Any]:
        """Analyze sentiment using configured method"""
        start_time = time.time()
        
        try:
            if self.sentiment_method == 'openai' and self.openai_api_key:
                result = self.analyze_sentiment_openai(text)
            elif self.sentiment_method == 'huggingface' and self.sentiment_pipeline:
                result = self.analyze_sentiment_huggingface(text)
            else:
                result = self._get_fallback_sentiment(text)
            
            # Add processing time
            result['processing_time'] = time.time() - start_time
            result['analysis_method'] = self.sentiment_method
            
            return result
        
        except Exception as e:
            logger.error(f"Sentiment analysis failed: {e}")
            fallback = self._get_fallback_sentiment(text)
            fallback['processing_time'] = time.time() - start_time
            fallback['analysis_method'] = 'fallback'
            return fallback
    
    def categorize_esg_openai(self, text: str) -> Dict[str, Any]:
        """Categorize ESG using OpenAI"""
        if not self.openai_api_key:
            raise ValueError("OpenAI API key not configured")
        
        try:
            prompt = f"""
            Analyze the following text and categorize it into Environmental, Social, or Governance (ESG) categories.

            Text: {text[:1000]}

            Please provide:
            1. Primary ESG category (environmental, social, or governance)
            2. Confidence score (0.0 to 1.0)
            3. Relevant subcategories
            4. Key topics identified
            5. Scores for all three ESG categories
            6. Brief reasoning for the classification

            ESG Categories:
            - Environmental: Climate change, carbon emissions, renewable energy, pollution, waste management, sustainability, environmental compliance
            - Social: Human rights, labor practices, employee relations, diversity & inclusion, health & safety, community engagement, customer satisfaction
            - Governance: Board structure, executive compensation, business ethics, corporate compliance, shareholder rights, transparency, risk management

            Format your response as JSON:
            {{
                "category": "environmental/social/governance",
                "confidence": 0.95,
                "subcategories": ["climate_change", "carbon_emissions"],
                "key_topics": ["renewable_energy", "sustainability"],
                "category_scores": {{
                    "environmental": 0.9,
                    "social": 0.1,
                    "governance": 0.0
                }},
                "reasoning": "Brief explanation of why this text belongs to the selected category"
            }}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an ESG analysis expert. Provide accurate ESG categorization in JSON format."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500,
                temperature=0.3
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group())
                return result
            else:
                return self._parse_esg_fallback(result_text)
        
        except Exception as e:
            logger.error(f"OpenAI ESG categorization failed: {e}")
            return self._get_fallback_esg(text)
    
    def categorize_esg_huggingface(self, text: str) -> Dict[str, Any]:
        """Categorize ESG using Hugging Face zero-shot classification"""
        if not self.zero_shot_classifier:
            logger.warning("Hugging Face zero-shot classifier not available, using fallback")
            return self._get_fallback_esg(text)
        
        try:
            # ESG categories
            candidate_labels = ['environmental', 'social', 'governance']
            
            # Truncate text if too long
            max_length = 512
            if len(text) > max_length:
                text = text[:max_length]
            
            result = self.zero_shot_classifier(text, candidate_labels)
            
            # Get the top category
            top_category = result['labels'][0]
            confidence = result['scores'][0]
            
            # Create category scores
            category_scores = {}
            for label, score in zip(result['labels'], result['scores']):
                category_scores[label] = score
            
            # Extract subcategories and topics based on keywords
            subcategories, key_topics = self._extract_esg_subtopics(text, top_category)
            
            return {
                'category': top_category,
                'confidence': confidence,
                'subcategories': subcategories,
                'key_topics': key_topics,
                'category_scores': category_scores,
                'reasoning': f"Text classified as {top_category} with {confidence:.2f} confidence using zero-shot classification."
            }
        
        except Exception as e:
            logger.error(f"Hugging Face ESG categorization failed: {e}")
            return self._get_fallback_esg(text)
    
    def categorize_esg(self, text: str) -> Dict[str, Any]:
        """Categorize ESG using configured method"""
        start_time = time.time()
        
        try:
            if self.esg_method == 'openai' and self.openai_api_key:
                result = self.categorize_esg_openai(text)
            elif self.esg_method == 'huggingface' and self.zero_shot_classifier:
                result = self.categorize_esg_huggingface(text)
            else:
                result = self._get_fallback_esg(text)
            
            # Add processing time
            result['processing_time'] = time.time() - start_time
            result['classification_method'] = self.esg_method
            
            return result
        
        except Exception as e:
            logger.error(f"ESG categorization failed: {e}")
            fallback = self._get_fallback_esg(text)
            fallback['processing_time'] = time.time() - start_time
            fallback['classification_method'] = 'fallback'
            return fallback
    
    def generate_summary(self, articles: List[Dict[str, Any]], company_name: str) -> Dict[str, Any]:
        """Generate AI-powered ESG summary"""
        if not self.openai_api_key:
            return self._get_fallback_summary(articles, company_name)
        
        try:
            # Prepare article summaries
            article_summaries = []
            for article in articles[:10]:  # Limit to 10 articles
                summary = f"Title: {article.get('title', '')}\nDescription: {article.get('description', '')}"
                article_summaries.append(summary)
            
            articles_text = "\n\n".join(article_summaries)
            
            prompt = f"""
            Based on the following ESG-related news articles about {company_name}, generate a comprehensive ESG summary.

            Articles:
            {articles_text}

            Please provide:
            1. Overall ESG performance summary (2-3 sentences)
            2. Key positive developments
            3. Major risks and concerns
            4. Top trending ESG topics
            5. Recommendations for improvement

            Format your response as JSON:
            {{
                "overall_summary": "Brief overview of ESG performance",
                "positive_developments": ["point1", "point2", "point3"],
                "major_risks": ["risk1", "risk2", "risk3"],
                "trending_topics": ["topic1", "topic2", "topic3"],
                "recommendations": ["recommendation1", "recommendation2", "recommendation3"]
            }}
            """
            
            response = openai.ChatCompletion.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are an ESG analysis expert. Provide comprehensive ESG summaries in JSON format."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=800,
                temperature=0.5
            )
            
            result_text = response.choices[0].message.content.strip()
            
            # Extract JSON from response
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
            else:
                return self._get_fallback_summary(articles, company_name)
        
        except Exception as e:
            logger.error(f"AI summary generation failed: {e}")
            return self._get_fallback_summary(articles, company_name)
    
    def _get_fallback_sentiment(self, text: str) -> Dict[str, Any]:
        """Fallback sentiment analysis using TextBlob"""
        try:
            blob = TextBlob(text)
            polarity = blob.sentiment.polarity
            
            # Determine sentiment
            if polarity > 0.1:
                sentiment = 'positive'
            elif polarity < -0.1:
                sentiment = 'negative'
            else:
                sentiment = 'neutral'
            
            confidence = abs(polarity)
            
            return {
                'sentiment': sentiment,
                'confidence': confidence,
                'sentiment_score': polarity,
                'positive_keywords': [],
                'negative_keywords': [],
                'emotion_scores': {}
            }
        except Exception as e:
            logger.error(f"Fallback sentiment analysis failed: {e}")
            return {
                'sentiment': 'neutral',
                'confidence': 0.5,
                'sentiment_score': 0.0,
                'positive_keywords': [],
                'negative_keywords': [],
                'emotion_scores': {}
            }
    
    def _get_fallback_esg(self, text: str) -> Dict[str, Any]:
        """Fallback ESG categorization using keyword matching"""
        text_lower = text.lower()
        
        # ESG keywords
        environmental_keywords = ['climate', 'carbon', 'emissions', 'renewable', 'energy', 'environment', 'sustainability', 'green', 'pollution', 'waste']
        social_keywords = ['employees', 'labor', 'human rights', 'diversity', 'community', 'health', 'safety', 'social', 'welfare', 'inclusion']
        governance_keywords = ['board', 'governance', 'ethics', 'compliance', 'corruption', 'transparency', 'shareholders', 'executive', 'risk', 'audit']
        
        # Count keyword matches
        env_count = sum(1 for keyword in environmental_keywords if keyword in text_lower)
        soc_count = sum(1 for keyword in social_keywords if keyword in text_lower)
        gov_count = sum(1 for keyword in governance_keywords if keyword in text_lower)
        
        # Determine category
        counts = {'environmental': env_count, 'social': soc_count, 'governance': gov_count}
        category = max(counts, key=counts.get)
        confidence = counts[category] / max(sum(counts.values()), 1)
        
        return {
            'category': category,
            'confidence': confidence,
            'subcategories': [],
            'key_topics': [],
            'category_scores': counts,
            'reasoning': f"Based on keyword matching: {counts}"
        }
    
    def _extract_esg_subtopics(self, text: str, category: str) -> Tuple[List[str], List[str]]:
        """Extract ESG subcategories and topics from text"""
        text_lower = text.lower()
        
        subcategories = []
        key_topics = []
        
        # Define subcategories and topics for each category
        esg_data = {
            'environmental': {
                'subcategories': ['climate_change', 'carbon_emissions', 'renewable_energy', 'energy_efficiency', 'waste_management'],
                'topics': ['sustainability', 'green_energy', 'carbon_footprint', 'environmental_impact']
            },
            'social': {
                'subcategories': ['human_rights', 'labor_practices', 'diversity_inclusion', 'health_safety', 'community_engagement'],
                'topics': ['employees', 'workplace', 'diversity', 'social_responsibility', 'stakeholder']
            },
            'governance': {
                'subcategories': ['board_structure', 'executive_compensation', 'business_ethics', 'corporate_compliance', 'risk_management'],
                'topics': ['transparency', 'accountability', 'leadership', 'ethics', 'compliance']
            }
        }
        
        if category in esg_data:
            for subcat in esg_data[category]['subcategories']:
                if any(word in text_lower for word in subcat.split('_')):
                    subcategories.append(subcat)
            
            for topic in esg_data[category]['topics']:
                if topic in text_lower:
                    key_topics.append(topic)
        
        return subcategories, key_topics
    
    def _get_fallback_summary(self, articles: List[Dict[str, Any]], company_name: str) -> Dict[str, Any]:
        """Fallback summary generation"""
        if not articles:
            return {
                'overall_summary': f"No ESG articles available for {company_name}.",
                'positive_developments': [],
                'major_risks': [],
                'trending_topics': [],
                'recommendations': ['Increase ESG disclosure and transparency']
            }
        
        # Simple keyword-based summary
        all_text = ' '.join([f"{a.get('title', '')} {a.get('description', '')}" for a in articles])
        text_lower = all_text.lower()
        
        # Count themes
        themes = {
            'environmental': text_lower.count('environment') + text_lower.count('climate') + text_lower.count('carbon'),
            'social': text_lower.count('social') + text_lower.count('employees') + text_lower.count('community'),
            'governance': text_lower.count('governance') + text_lower.count('board') + text_lower.count('ethics')
        }
        
        main_theme = max(themes, key=themes.get)
        
        return {
            'overall_summary': f"{company_name} has {len(articles)} recent ESG-related articles, with focus on {main_theme} aspects.",
            'positive_developments': ['Company addressing ESG concerns', 'Increased transparency in reporting'],
            'major_risks': ['Limited ESG disclosure', 'Potential regulatory compliance issues'],
            'trending_topics': list(set([a.get('tags', [''])[0] for a in articles if a.get('tags')])),
            'recommendations': ['Enhance ESG reporting', 'Implement comprehensive ESG strategy']
        }
    
    def _parse_sentiment_fallback(self, text: str) -> Dict[str, Any]:
        """Parse sentiment from text when JSON extraction fails"""
        # Simple regex-based parsing
        sentiment_match = re.search(r'"sentiment":\s*"([^"]+)"', text)
        confidence_match = re.search(r'"confidence":\s*([\d.]+)', text)
        score_match = re.search(r'"sentiment_score":\s*([-\d.]+)', text)
        
        return {
            'sentiment': sentiment_match.group(1) if sentiment_match else 'neutral',
            'confidence': float(confidence_match.group(1)) if confidence_match else 0.5,
            'sentiment_score': float(score_match.group(1)) if score_match else 0.0,
            'positive_keywords': [],
            'negative_keywords': [],
            'emotion_scores': {}
        }
    
    def _parse_esg_fallback(self, text: str) -> Dict[str, Any]:
        """Parse ESG categorization from text when JSON extraction fails"""
        # Simple regex-based parsing
        category_match = re.search(r'"category":\s*"([^"]+)"', text)
        confidence_match = re.search(r'"confidence":\s*([\d.]+)', text)
        
        return {
            'category': category_match.group(1) if category_match else 'environmental',
            'confidence': float(confidence_match.group(1)) if confidence_match else 0.5,
            'subcategories': [],
            'key_topics': [],
            'category_scores': {'environmental': 0.33, 'social': 0.33, 'governance': 0.33},
            'reasoning': 'Fallback parsing due to JSON extraction failure'
        }

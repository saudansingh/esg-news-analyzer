import React, { useState, useEffect } from 'react';
import { articlesAPI } from '../services/api';
import LoadingSpinner from '../components/LoadingSpinner';
import ArticleCard from '../components/ArticleCard';

const ArticleList = () => {
  const [articles, setArticles] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    company_name: '',
    sentiment: '',
    esg_category: ''
  });

  useEffect(() => {
    loadArticles();
  }, [filters]); // eslint-disable-line react-hooks/exhaustive-deps

  const loadArticles = async () => {
    try {
      setLoading(true);
      const response = await articlesAPI.getAll(filters);
      setArticles(response.data.articles || []);
      setLoading(false);
    } catch (error) {
      console.error('Failed to load articles:', error);
      setLoading(false);
    }
  };

  const handleFilterChange = (key, value) => {
    setFilters(prev => ({
      ...prev,
      [key]: value
    }));
  };

  if (loading) {
    return <LoadingSpinner />;
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-4">📰 ESG Articles</h1>
        <p className="text-gray-300">
          Browse and filter ESG-related news articles with sentiment analysis and categorization
        </p>
      </div>

      {/* Filters */}
      <div className="card">
        <h3 className="text-lg font-semibold text-white mb-4">Filters</h3>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Company
            </label>
            <select
              value={filters.company_name}
              onChange={(e) => handleFilterChange('company_name', e.target.value)}
              className="form-input"
            >
              <option value="">All Companies</option>
              <option value="Tesla">Tesla</option>
              <option value="Amazon">Amazon</option>
              <option value="Microsoft">Microsoft</option>
              <option value="BP">BP</option>
              <option value="Unilever">Unilever</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              Sentiment
            </label>
            <select
              value={filters.sentiment}
              onChange={(e) => handleFilterChange('sentiment', e.target.value)}
              className="form-input"
            >
              <option value="">All Sentiments</option>
              <option value="positive">Positive</option>
              <option value="negative">Negative</option>
              <option value="neutral">Neutral</option>
            </select>
          </div>
          
          <div>
            <label className="block text-sm font-medium text-gray-300 mb-2">
              ESG Category
            </label>
            <select
              value={filters.esg_category}
              onChange={(e) => handleFilterChange('esg_category', e.target.value)}
              className="form-input"
            >
              <option value="">All Categories</option>
              <option value="environmental">Environmental</option>
              <option value="social">Social</option>
              <option value="governance">Governance</option>
            </select>
          </div>
        </div>
      </div>

      {/* Articles List */}
      <div>
        <div className="flex justify-between items-center mb-6">
          <h3 className="text-xl font-semibold text-white">
            Articles ({articles.length})
          </h3>
        </div>
        
        {articles.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-gray-300">No articles found matching the current filters.</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {articles.map((article) => (
              <ArticleCard key={article.id} article={article} />
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default ArticleList;

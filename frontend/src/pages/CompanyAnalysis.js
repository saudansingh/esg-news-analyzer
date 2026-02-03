import React, { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { toast } from 'react-hot-toast';
import { dashboardAPI, watchlistAPI } from '../services/api';
import LoadingSpinner from '../components/LoadingSpinner';
import SentimentPieChart from '../components/charts/SentimentPieChart';
import ESGBarChart from '../components/charts/ESGBarChart';
import AISummary from '../components/AISummary';

const CompanyAnalysis = () => {
  const { companyName } = useParams();
  const [companyData, setCompanyData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    if (companyName) {
      loadCompanyData();
    }
  }, [companyName]); // eslint-disable-line react-hooks/exhaustive-deps

  const loadCompanyData = async () => {
    try {
      setLoading(true);
      const response = await dashboardAPI.getCompanyDashboard(companyName);
      setCompanyData(response.data);
      setLoading(false);
    } catch (err) {
      setError('Company not found');
      setLoading(false);
      toast.error('Failed to load company data');
    }
  };

  const handleAddToWatchlist = async () => {
    try {
      await watchlistAPI.add(companyData.company.id);
      toast.success(`${companyData.company.name} added to watchlist`);
    } catch (err) {
      toast.error('Failed to add to watchlist');
    }
  };

  if (loading) {
    return <LoadingSpinner />;
  }

  if (error || !companyData) {
    return (
      <div className="text-center py-12">
        <h2 className="text-2xl font-bold text-white mb-4">Company Not Found</h2>
        <p className="text-gray-300 mb-6">{error}</p>
        <Link to="/" className="btn btn-primary">
          Back to Dashboard
        </Link>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="flex justify-between items-start">
        <div>
          <Link to="/" className="text-blue-400 hover:text-blue-300 mb-4 inline-block">
            ← Back to Dashboard
          </Link>
          <h1 className="text-3xl font-bold text-white">
            {companyData.company.name} Analysis
          </h1>
          <div className="flex items-center space-x-4 mt-2 text-sm text-gray-300">
            <span>{companyData.company.industry}</span>
            <span>•</span>
            <span>ESG Score: {companyData.company.esg_score}</span>
          </div>
        </div>
        
        <div className="flex space-x-2">
          <button
            onClick={handleAddToWatchlist}
            className="btn btn-secondary"
          >
            ⭐ Add to Watchlist
          </button>
        </div>
      </div>

      {/* Overview */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Overview</h3>
          <div className="space-y-2">
            <div className="flex justify-between">
              <span className="text-gray-400">Total Articles:</span>
              <span className="text-white">{companyData.overview.total_articles}</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Unique Sources:</span>
              <span className="text-white">{companyData.overview.unique_sources}</span>
            </div>
          </div>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">Sentiment Distribution</h3>
          <SentimentPieChart data={companyData.sentiment_analysis.distribution} />
        </div>
        
        <div className="card">
          <h3 className="text-lg font-semibold text-white mb-4">ESG Category Distribution</h3>
          <ESGBarChart data={companyData.esg_analysis.distribution} />
        </div>
      </div>

      {/* AI Summary */}
      {companyData.ai_summary && (
        <AISummary summary={companyData.ai_summary} />
      )}

      {/* Recent Articles */}
      <div>
        <h3 className="text-2xl font-bold text-white mb-6">Recent Articles</h3>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {companyData.recent_articles.map((article) => (
            <div key={article.id} className="card">
              <div className="flex justify-between items-start mb-3">
                <h4 className="text-lg font-semibold text-white flex-1 mr-4">
                  {article.title}
                </h4>
                <span className={`badge badge-${article.sentiment}`}>
                  {article.sentiment}
                </span>
              </div>
              <p className="text-gray-300 mb-4 text-sm">{article.content}</p>
              <div className="flex gap-2 flex-wrap">
                <span className={`badge badge-${article.esg_category}`}>
                  {article.esg_category}
                </span>
                <span className="bg-white bg-opacity-20 px-2 py-1 rounded text-xs text-gray-300">
                  {article.source}
                </span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default CompanyAnalysis;

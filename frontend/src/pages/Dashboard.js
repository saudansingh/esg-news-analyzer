import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { toast } from 'react-hot-toast';
import { companiesAPI, articlesAPI, dashboardAPI } from '../services/api';
import LoadingSpinner from '../components/LoadingSpinner';
import StatsCard from '../components/StatsCard';
import CompanyCard from '../components/CompanyCard';
import ArticleCard from '../components/ArticleCard';
import AlertCard from '../components/AlertCard';

const Dashboard = () => {
  const [companies, setCompanies] = useState([]);
  const [articles, setArticles] = useState([]);
  const [dashboardData, setDashboardData] = useState(null);
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const [companiesRes, articlesRes, dashboardRes, alertsRes] = await Promise.all([
        companiesAPI.getAll(),
        articlesAPI.getAll(),
        dashboardAPI.getOverview(),
        dashboardAPI.getAlerts()
      ]);
      
      setCompanies(companiesRes.data.companies || []);
      setArticles(articlesRes.data.articles || []);
      setDashboardData(dashboardRes.data);
      setAlerts(alertsRes.data.alerts || []);
      setLoading(false);
    } catch (err) {
      setError('Failed to load dashboard data');
      setLoading(false);
      toast.error('Failed to load dashboard data');
    }
  };

  if (loading) {
    return <LoadingSpinner />;
  }

  if (error) {
    return (
      <div className="text-center py-12">
        <h2 className="text-2xl font-bold text-white mb-4">Error</h2>
        <p className="text-gray-300 mb-6">{error}</p>
        <button onClick={loadDashboardData} className="btn btn-primary">
          Retry
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div className="text-center">
        <h1 className="text-4xl font-bold text-white mb-4">
          🌍 ESG News Analyzer Dashboard
        </h1>
        <p className="text-gray-300 text-lg">
          AI-powered Environmental, Social & Governance Analysis Platform
        </p>
      </div>

      {/* Stats Overview */}
      {dashboardData && (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <StatsCard
            title="Total Companies"
            value={dashboardData.statistics.total_companies}
            icon="🏢"
            color="blue"
          />
          <StatsCard
            title="Total Articles"
            value={dashboardData.statistics.total_articles}
            icon="📰"
            color="green"
          />
          <StatsCard
            title="Avg ESG Score"
            value={dashboardData.statistics.average_esg_score.toFixed(1)}
            icon="📊"
            color="purple"
          />
          <StatsCard
            title="AI Analyses"
            value={dashboardData.statistics.articles_analyzed}
            icon="🤖"
            color="orange"
          />
        </div>
      )}

      {/* Companies Section */}
      <div>
        <h2 className="text-2xl font-bold text-white mb-6">📊 Companies Analysis</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {companies.map((company) => (
            <CompanyCard
              key={company.id}
              company={company}
            />
          ))}
        </div>
      </div>

      {/* Articles Section */}
      <div>
        <div className="flex justify-between items-center mb-6">
          <h2 className="text-2xl font-bold text-white">📰 Recent ESG Articles</h2>
          <Link to="/articles" className="btn btn-secondary">
            View All Articles
          </Link>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {articles.slice(0, 6).map((article) => (
            <ArticleCard key={article.id} article={article} />
          ))}
        </div>
      </div>

      {/* Alerts Section */}
      {alerts.length > 0 && (
        <div>
          <h2 className="text-2xl font-bold text-white mb-6">🚨 Recent Alerts</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {alerts.slice(0, 4).map((alert) => (
              <AlertCard key={alert.id} alert={alert} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default Dashboard;

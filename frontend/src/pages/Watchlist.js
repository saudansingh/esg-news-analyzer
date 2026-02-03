import React, { useState, useEffect } from 'react';
import { toast } from 'react-hot-toast';
import { watchlistAPI, companiesAPI } from '../services/api';
import LoadingSpinner from '../components/LoadingSpinner';

const Watchlist = () => {
  const [watchlist, setWatchlist] = useState([]);
  const [companies, setCompanies] = useState({});
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadWatchlist();
  }, []);

  const loadWatchlist = async () => {
    try {
      setLoading(true);
      const watchlistRes = await watchlistAPI.get();
      const companiesRes = await companiesAPI.getAll();
      
      setWatchlist(watchlistRes.data.watchlist || []);
      
      // Create a map of company data for easy lookup
      const companyMap = {};
      companiesRes.data.companies.forEach(company => {
        companyMap[company.id] = company;
      });
      setCompanies(companyMap);
      
      setLoading(false);
    } catch (error) {
      console.error('Failed to load watchlist:', error);
      setLoading(false);
    }
  };

  const handleRemoveFromWatchlist = async (companyId) => {
    try {
      await watchlistAPI.remove(companyId);
      toast.success('Removed from watchlist');
      loadWatchlist();
    } catch (error) {
      toast.error('Failed to remove from watchlist');
    }
  };

  if (loading) {
    return <LoadingSpinner />;
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-white mb-4">⭐ Company Watchlist</h1>
        <p className="text-gray-300">
          Track your favorite companies and monitor their ESG performance
        </p>
      </div>

      {/* Watchlist */}
      <div>
        <h3 className="text-xl font-semibold text-white mb-6">
          Your Watchlist ({watchlist.length})
        </h3>
        
        {watchlist.length === 0 ? (
          <div className="text-center py-12">
            <p className="text-gray-300 mb-4">No companies in your watchlist yet.</p>
            <p className="text-gray-400">
              Browse companies and add them to your watchlist to track their ESG performance.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {watchlist.map((item) => {
              const company = companies[item.company_id];
              if (!company) return null;
              
              return (
                <div key={item.company_id} className="card">
                  <div className="flex justify-between items-start mb-4">
                    <div>
                      <h3 className="text-xl font-bold text-white">
                        {company.name}
                      </h3>
                      <p className="text-sm text-gray-400">{company.industry}</p>
                    </div>
                    <button
                      onClick={() => handleRemoveFromWatchlist(item.company_id)}
                      className="text-red-400 hover:text-red-300"
                    >
                      ✕
                    </button>
                  </div>
                  
                  <div className="space-y-2">
                    <div className="flex justify-between">
                      <span className="text-gray-400">ESG Score:</span>
                      <span className="text-green-400 font-semibold">
                        {company.esg_score}
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span className="text-gray-400">Added:</span>
                      <span className="text-gray-300 text-sm">
                        {new Date(item.added_at).toLocaleDateString()}
                      </span>
                    </div>
                  </div>
                  
                  <div className="mt-4">
                    <a
                      href={`/company/${company.name}`}
                      className="btn btn-primary w-full text-center"
                    >
                      View Analysis
                    </a>
                  </div>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default Watchlist;

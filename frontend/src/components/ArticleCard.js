import React from 'react';

const ArticleCard = ({ article }) => {
  const getSentimentBadgeClass = (sentiment) => {
    switch (sentiment) {
      case 'positive':
        return 'badge-positive';
      case 'negative':
        return 'badge-negative';
      case 'neutral':
        return 'badge-neutral';
      default:
        return 'badge-neutral';
    }
  };

  const getESGBadgeClass = (category) => {
    switch (category) {
      case 'environmental':
        return 'badge-environmental';
      case 'social':
        return 'badge-social';
      case 'governance':
        return 'badge-governance';
      default:
        return 'badge-environmental';
    }
  };

  return (
    <div className="card hover-scale">
      <div className="flex justify-between items-start mb-3">
        <h3 className="text-lg font-semibold text-white flex-1 mr-4">
          {article.title}
        </h3>
        <span className={`badge ${getSentimentBadgeClass(article.sentiment)}`}>
          {article.sentiment}
        </span>
      </div>
      
      <p className="text-gray-300 mb-4 text-sm line-clamp-3">
        {article.content}
      </p>
      
      <div className="flex gap-2 flex-wrap mb-3">
        <span className={`badge ${getESGBadgeClass(article.esg_category)}`}>
          {article.esg_category}
        </span>
        <span className="bg-white bg-opacity-20 px-2 py-1 rounded text-xs text-gray-300">
          {article.source}
        </span>
      </div>
      
      <div className="flex gap-2 flex-wrap">
        {article.key_topics?.map((topic, index) => (
          <span
            key={index}
            className="bg-white bg-opacity-10 px-2 py-1 rounded text-xs text-gray-300"
          >
            {topic}
          </span>
        ))}
      </div>
      
      <div className="mt-4 text-xs text-gray-400">
        {new Date(article.published_date).toLocaleDateString()}
      </div>
    </div>
  );
};

export default ArticleCard;

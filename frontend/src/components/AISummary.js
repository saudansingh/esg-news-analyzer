import React from 'react';

const AISummary = ({ summary }) => {
  return (
    <div className="card">
      <h3 className="text-xl font-bold text-white mb-4 flex items-center">
        <span className="mr-2">🤖</span> AI-Powered Summary
      </h3>
      
      <div className="space-y-4">
        {/* Overall Assessment */}
        <div>
          <h4 className="font-semibold text-green-400 mb-2">Overall Assessment</h4>
          <p className="text-gray-300 text-sm">{summary.overall_summary}</p>
        </div>
        
        {/* Positive Developments */}
        <div>
          <h4 className="font-semibold text-green-400 mb-2">Positive Developments</h4>
          <ul className="list-disc list-inside text-gray-300 text-sm space-y-1">
            {summary.positive_developments?.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>
        
        {/* Major Concerns */}
        <div>
          <h4 className="font-semibold text-yellow-400 mb-2">Areas of Concern</h4>
          <ul className="list-disc list-inside text-gray-300 text-sm space-y-1">
            {summary.major_concerns?.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>
        
        {/* Trending Topics */}
        <div>
          <h4 className="font-semibold text-blue-400 mb-2">Trending Topics</h4>
          <div className="flex flex-wrap gap-2">
            {summary.trending_topics?.map((topic, index) => (
              <span
                key={index}
                className="bg-blue-500 bg-opacity-20 px-3 py-1 rounded-full text-xs text-blue-300"
              >
                {topic}
              </span>
            ))}
          </div>
        </div>
        
        {/* Recommendations */}
        <div>
          <h4 className="font-semibold text-purple-400 mb-2">Recommendations</h4>
          <ul className="list-disc list-inside text-gray-300 text-sm space-y-1">
            {summary.recommendations?.map((item, index) => (
              <li key={index}>{item}</li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
};

export default AISummary;

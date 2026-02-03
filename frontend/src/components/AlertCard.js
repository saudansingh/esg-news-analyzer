import React from 'react';

const AlertCard = ({ alert }) => {
  return (
    <div className="card border-l-4 border-yellow-400">
      <div className="flex items-start">
        <span className="text-yellow-400 mr-3 text-xl">⚠️</span>
        <div className="flex-1">
          <h4 className="font-semibold text-white mb-1">{alert.company_name}</h4>
          <p className="text-sm text-gray-300 mb-2">{alert.message}</p>
          <p className="text-xs text-gray-400">
            {new Date(alert.timestamp).toLocaleDateString()}
          </p>
        </div>
      </div>
    </div>
  );
};

export default AlertCard;

import React from 'react';
import { Link } from 'react-router-dom';

const CompanyCard = ({ company }) => {
  return (
    <Link to={`/company/${company.name}`} className="block">
      <div className="card hover-scale cursor-pointer">
        <div className="flex justify-between items-start mb-4">
          <div>
            <h3 className="text-xl font-bold text-white">{company.name}</h3>
            <p className="text-sm text-gray-400">{company.industry}</p>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-400">ESG Score</p>
            <p className="text-2xl font-bold text-green-400">{company.esg_score}</p>
          </div>
        </div>
        <div className="space-y-1 text-sm">
          <p className="text-gray-400">Sector: {company.sector}</p>
          <p className="text-gray-400">Founded: {company.founded}</p>
        </div>
        <div className="mt-4 flex items-center text-blue-400 text-sm">
          <span>View Analysis →</span>
        </div>
      </div>
    </Link>
  );
};

export default CompanyCard;

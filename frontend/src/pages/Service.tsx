// src/pages/Service.tsx

import React from "react";
import { Headphones, Clock, Users, MessageSquare } from "lucide-react";

export const Service: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Page Header */}
        <div className="mb-8">
          <div className="flex items-center space-x-3 mb-3">
            <div className="w-10 h-10 bg-indigo-100 rounded-lg flex items-center justify-center text-indigo-600">
              <Headphones size={24} />
            </div>
            <h1 className="text-3xl font-bold text-gray-900">
              Service Operations
            </h1>
          </div>
          <p className="text-gray-600 text-lg">
            Optimize customer service workflows, track support ticket patterns,
            and improve response times across all communication channels.
          </p>
        </div>

        {/* Info Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <Clock size={24} className="text-blue-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Response Times
            </h3>
            <p className="text-gray-600 text-sm">
              Monitor and optimize average response times across all service
              channels.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <Users size={24} className="text-green-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Customer Satisfaction
            </h3>
            <p className="text-gray-600 text-sm">
              Track customer sentiment and satisfaction levels through
              communication analysis.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <MessageSquare size={24} className="text-purple-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Ticket Management
            </h3>
            <p className="text-gray-600 text-sm">
              Analyze support ticket patterns and identify common customer
              issues.
            </p>
          </div>
        </div>

        {/* Placeholder Content Area */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12">
          <div className="text-center max-w-2xl mx-auto">
            <div className="w-16 h-16 bg-indigo-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <Headphones size={32} className="text-indigo-600" />
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-3">
              Service Analytics Coming Soon
            </h2>
            <p className="text-gray-600 mb-6">
              This section will feature customer service dashboards, response
              time analytics, ticket management insights, and customer
              satisfaction metrics.
            </p>
            <div className="inline-block bg-indigo-50 border border-indigo-200 rounded-lg px-4 py-2 text-indigo-700 text-sm font-medium">
              In Development
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

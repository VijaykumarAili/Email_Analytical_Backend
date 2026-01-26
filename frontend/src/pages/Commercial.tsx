// src/pages/Commercial.tsx

import React from "react";
import { TrendingUp, ShoppingCart, BarChart, Award } from "lucide-react";

export const Commercial: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Page Header */}
        <div className="mb-8">
          <div className="flex items-center space-x-3 mb-3">
            <div className="w-10 h-10 bg-purple-100 rounded-lg flex items-center justify-center text-purple-600">
              <TrendingUp size={24} />
            </div>
            <h1 className="text-3xl font-bold text-gray-900">
              Commercial Intelligence
            </h1>
          </div>
          <p className="text-gray-600 text-lg">
            Track sales communications, customer engagement, and commercial
            opportunities through intelligent email analysis and pattern
            recognition.
          </p>
        </div>

        {/* Info Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <ShoppingCart size={24} className="text-orange-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Sales Pipeline
            </h3>
            <p className="text-gray-600 text-sm">
              Monitor sales-related communications and track deal progression
              through email insights.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <BarChart size={24} className="text-cyan-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Revenue Analytics
            </h3>
            <p className="text-gray-600 text-sm">
              Analyze commercial performance and identify revenue-generating
              opportunities.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <Award size={24} className="text-yellow-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Customer Success
            </h3>
            <p className="text-gray-600 text-sm">
              Track customer engagement metrics and measure satisfaction through
              communication patterns.
            </p>
          </div>
        </div>

        {/* Placeholder Content Area */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12">
          <div className="text-center max-w-2xl mx-auto">
            <div className="w-16 h-16 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <TrendingUp size={32} className="text-purple-600" />
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-3">
              Commercial Analytics Coming Soon
            </h2>
            <p className="text-gray-600 mb-6">
              This section will feature sales intelligence dashboards, customer
              engagement metrics, revenue analytics, and commercial opportunity
              tracking.
            </p>
            <div className="inline-block bg-purple-50 border border-purple-200 rounded-lg px-4 py-2 text-purple-700 text-sm font-medium">
              In Development
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

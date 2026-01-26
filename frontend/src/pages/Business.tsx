// src/pages/Business.tsx

import React from "react";
import { Briefcase, TrendingUp, Users, Target } from "lucide-react";

export const Business: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Page Header */}
        <div className="mb-8">
          <div className="flex items-center space-x-3 mb-3">
            <div className="w-10 h-10 bg-blue-100 rounded-lg flex items-center justify-center text-blue-600">
              <Briefcase size={24} />
            </div>
            <h1 className="text-3xl font-bold text-gray-900">
              Business Intelligence
            </h1>
          </div>
          <p className="text-gray-600 text-lg">
            Track business-critical communications and identify strategic trends
            across your organization's email intelligence data.
          </p>
        </div>

        {/* Info Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <TrendingUp size={24} className="text-green-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Trend Analysis
            </h3>
            <p className="text-gray-600 text-sm">
              Monitor communication patterns and identify emerging business
              opportunities.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <Users size={24} className="text-purple-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Stakeholder Insights
            </h3>
            <p className="text-gray-600 text-sm">
              Understand key stakeholder engagement and communication frequency.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <Target size={24} className="text-orange-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Strategic Metrics
            </h3>
            <p className="text-gray-600 text-sm">
              Track business KPIs and measure communication effectiveness.
            </p>
          </div>
        </div>

        {/* Placeholder Content Area */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12">
          <div className="text-center max-w-2xl mx-auto">
            <div className="w-16 h-16 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <Briefcase size={32} className="text-blue-600" />
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-3">
              Business Analytics Coming Soon
            </h2>
            <p className="text-gray-600 mb-6">
              This section will feature comprehensive business intelligence
              dashboards, communication trend analysis, and strategic insights
              derived from your email data.
            </p>
            <div className="inline-block bg-blue-50 border border-blue-200 rounded-lg px-4 py-2 text-blue-700 text-sm font-medium">
              In Development
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

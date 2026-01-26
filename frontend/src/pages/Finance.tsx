// src/pages/Finance.tsx

import React from "react";
import { DollarSign, PieChart, AlertCircle, FileText } from "lucide-react";

export const Finance: React.FC = () => {
  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {/* Page Header */}
        <div className="mb-8">
          <div className="flex items-center space-x-3 mb-3">
            <div className="w-10 h-10 bg-green-100 rounded-lg flex items-center justify-center text-green-600">
              <DollarSign size={24} />
            </div>
            <h1 className="text-3xl font-bold text-gray-900">
              Financial Monitoring
            </h1>
          </div>
          <p className="text-gray-600 text-lg">
            Analyze financial communications, transaction alerts, and
            payment-related correspondence with intelligent categorization and
            risk assessment.
          </p>
        </div>

        {/* Info Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <PieChart size={24} className="text-blue-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Transaction Analysis
            </h3>
            <p className="text-gray-600 text-sm">
              Monitor payment notifications and financial transaction patterns
              in real-time.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <AlertCircle size={24} className="text-red-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Risk Alerts
            </h3>
            <p className="text-gray-600 text-sm">
              Detect and flag potentially fraudulent or high-risk financial
              communications.
            </p>
          </div>

          <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
            <FileText size={24} className="text-indigo-600 mb-3" />
            <h3 className="text-lg font-semibold text-gray-900 mb-2">
              Compliance Tracking
            </h3>
            <p className="text-gray-600 text-sm">
              Ensure regulatory compliance and maintain audit trails for
              financial correspondence.
            </p>
          </div>
        </div>

        {/* Placeholder Content Area */}
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-12">
          <div className="text-center max-w-2xl mx-auto">
            <div className="w-16 h-16 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-4">
              <DollarSign size={32} className="text-green-600" />
            </div>
            <h2 className="text-2xl font-bold text-gray-900 mb-3">
              Financial Analytics Coming Soon
            </h2>
            <p className="text-gray-600 mb-6">
              This section will feature financial intelligence dashboards,
              transaction monitoring, risk assessment tools, and compliance
              reporting capabilities.
            </p>
            <div className="inline-block bg-green-50 border border-green-200 rounded-lg px-4 py-2 text-green-700 text-sm font-medium">
              In Development
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

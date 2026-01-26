// src/components/KPICards.tsx

import React from "react";
import {
  TrendingUp,
  Mail,
  CheckCircle,
  Clock,
  AlertCircle,
} from "lucide-react";
import { DashboardStats } from "../types/analytics";

interface KPICardProps {
  title: string;
  value: string | number;
  icon: React.ReactNode;
  color: string;
}

const KPICard: React.FC<KPICardProps> = ({ title, value, icon, color }) => (
  <div className="bg-white rounded-lg shadow p-6 flex items-center space-x-4">
    <div className={`p-3 rounded-full ${color}`}>{icon}</div>
    <div>
      <p className="text-sm text-gray-600">{title}</p>
      <p className="text-2xl font-bold text-gray-800">{value}</p>
    </div>
  </div>
);

interface KPICardsProps {
  stats: DashboardStats | null;
}

export const KPICards: React.FC<KPICardsProps> = ({ stats }) => {
  if (!stats) return null;

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 mb-6">
      <KPICard
        title="Total Emails"
        value={stats.total_emails}
        icon={<Mail className="text-white" size={24} />}
        color="bg-blue-500"
      />
      <KPICard
        title="Processed"
        value={stats.processed_emails}
        icon={<CheckCircle className="text-white" size={24} />}
        color="bg-green-500"
      />
      <KPICard
        title="Pending"
        value={stats.pending_emails}
        icon={<Clock className="text-white" size={24} />}
        color="bg-yellow-500"
      />
      <KPICard
        title="Failed"
        value={stats.failed_emails}
        icon={<AlertCircle className="text-white" size={24} />}
        color="bg-red-500"
      />
      <KPICard
        title="Avg Processing (ms)"
        value={Math.round(stats.avg_processing_time_ms)}
        icon={<TrendingUp className="text-white" size={24} />}
        color="bg-purple-500"
      />
    </div>
  );
};

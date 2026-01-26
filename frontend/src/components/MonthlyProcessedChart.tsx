// src/components/MonthlyProcessedChart.tsx

import React from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { Email } from "../types/analytics";
import { aggregateByMonth } from "../utils/aggregations";

interface MonthlyProcessedChartProps {
  emails?: Email[];
}

export const MonthlyProcessedChart: React.FC<MonthlyProcessedChartProps> = ({
  emails,
}) => {
  if (!emails || emails.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow p-6 text-gray-500">
        No email data available
      </div>
    );
  }

  const data = aggregateByMonth(emails);

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">
        Monthly Processed Emails
      </h3>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="month" />
          <YAxis
            label={{ value: "Count", angle: -90, position: "insideLeft" }}
          />
          <Tooltip />
          <Bar dataKey="count" fill="#10b981" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

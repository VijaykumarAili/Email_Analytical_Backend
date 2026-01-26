// src/components/HourlyProcessedChart.tsx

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
import { aggregateByHour } from "../utils/aggregations";

interface HourlyProcessedChartProps {
  emails?: Email[];
}

export const HourlyProcessedChart: React.FC<HourlyProcessedChartProps> = ({
  emails,
}) => {
  if (!emails || emails.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow p-6 text-gray-500">
        No email data available
      </div>
    );
  }

  const data = aggregateByHour(emails);

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">
        Hourly Processed Emails (Today)
      </h3>
      <ResponsiveContainer width="100%" height={300}>
        <BarChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis
            dataKey="hour"
            label={{ value: "Hour", position: "insideBottom", offset: -5 }}
          />
          <YAxis
            label={{ value: "Count", angle: -90, position: "insideLeft" }}
          />
          <Tooltip />
          <Bar dataKey="count" fill="#3b82f6" />
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
};

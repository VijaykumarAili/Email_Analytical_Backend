// src/components/PriorityDistributionChart.tsx

import React from "react";
import { PieChart, Pie, Cell, Tooltip, ResponsiveContainer } from "recharts";

interface PriorityDistributionChartProps {
  distribution?: Array<{
    priority: string;
    email_count: number;
  }>;
}

export const PriorityDistributionChart: React.FC<
  PriorityDistributionChartProps
> = ({ distribution }) => {
  // Convert object → array
  const data = distribution
    ? Object.entries(distribution).map(([priority, email_count]) => ({
        priority,
        email_count,
      }))
    : [];

  if (data.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow p-6 text-gray-500">
        No priority distribution data available
      </div>
    );
  }

  const COLORS = ["#10b981", "#3b82f6", "#f59e0b", "#ef4444"];

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">
        Priority Distribution
      </h3>
      <ResponsiveContainer width="100%" height={300}>
        <PieChart>
          <Pie
            data={data}
            dataKey="email_count"
            nameKey="priority"
            cx="50%"
            cy="50%"
            outerRadius={100}
            label={({ payload }) =>
              `${payload.priority}: ${payload.email_count}`
            }
          >
            {data.map((_, index) => (
              <Cell
                key={`cell-${index}`}
                fill={COLORS[index % COLORS.length]}
              />
            ))}
          </Pie>
          <Tooltip />
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
};

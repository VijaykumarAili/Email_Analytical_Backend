// src/components/TurnaroundTrendChart.tsx

import React from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { TurnaroundTrend } from "../types/analytics";

interface TurnaroundTrendChartProps {
  trends?: TurnaroundTrend[];
}

export const TurnaroundTrendChart: React.FC<TurnaroundTrendChartProps> = ({
  trends,
}) => {
  if (!trends || trends.length === 0) {
    return (
      <div className="bg-white rounded-lg shadow p-6 text-gray-500">
        No turnaround trend data available
      </div>
    );
  }

  const data = trends.map((t) => ({
    date: new Date(t.date).toISOString().split("T")[0], // stable format
    time: Number.isFinite(t.avg_processing_time_ms)
      ? Math.round(t.avg_processing_time_ms)
      : 0,
  }));

  return (
    <div className="bg-white rounded-lg shadow p-6">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">
        Turnaround Time Trend (30 Days)
      </h3>
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={data}>
          <CartesianGrid strokeDasharray="3 3" />
          <XAxis dataKey="date" />
          <YAxis
            label={{ value: "Time (ms)", angle: -90, position: "insideLeft" }}
          />
          <Tooltip />
          <Legend />
          <Line
            type="monotone"
            dataKey="time"
            stroke="#8b5cf6"
            strokeWidth={2}
            name="Avg Time (ms)"
          />
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
};

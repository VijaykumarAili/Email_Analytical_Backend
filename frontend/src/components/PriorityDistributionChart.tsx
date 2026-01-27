import React from "react";
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
} from "recharts";

interface PriorityDistributionChartProps {
  distribution: { priority: string; email_count: number }[];
}

const COLORS = {
  urgent: "#ef4444", // red-500
  high: "#f97316", // orange-500
  medium: "#eab308", // yellow-500
  low: "#22c55e", // green-500
};

const PriorityDistributionChart: React.FC<PriorityDistributionChartProps> = ({
  distribution,
}) => {
  const priorityOrder = ["urgent", "high", "medium", "low"];

  const sortedData = [...distribution].sort(
    (a, b) =>
      priorityOrder.indexOf(a.priority) - priorityOrder.indexOf(b.priority),
  );

  return (
    <div className="bg-white p-6 rounded-lg shadow-sm border border-gray-100">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">
        Priority Distribution
      </h3>
      <div className="h-64">
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            data={sortedData}
            layout="vertical"
            margin={{ top: 5, right: 30, left: 40, bottom: 5 }}
          >
            <CartesianGrid strokeDasharray="3 3" horizontal={false} />
            <XAxis type="number" />
            <YAxis
              dataKey="priority"
              type="category"
              tickFormatter={(value) =>
                value.charAt(0).toUpperCase() + value.slice(1)
              }
            />
            {/* FIX: Changed (value: number) to (value: any) to satisfy TypeScript */}
            <Tooltip
              formatter={(value: any) => [value, "Emails"]}
              labelFormatter={(label) =>
                label.charAt(0).toUpperCase() + label.slice(1)
              }
            />
            <Bar dataKey="email_count" radius={[0, 4, 4, 0]}>
              {sortedData.map((entry, index) => (
                <Cell
                  key={`cell-${index}`}
                  fill={
                    COLORS[entry.priority as keyof typeof COLORS] || "#94a3b8"
                  }
                />
              ))}
            </Bar>
          </BarChart>
        </ResponsiveContainer>
      </div>
    </div>
  );
};

export default PriorityDistributionChart;
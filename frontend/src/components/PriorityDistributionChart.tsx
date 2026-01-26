import React from "react";
import { Filter } from "lucide-react";
import { PriorityFilter as PriorityFilterType } from "../types/types";

// ────────────────────────────────────────────
// PRIORITY FILTER DROPDOWN COMPONENT
// ────────────────────────────────────────────

interface PriorityFilterProps {
  currentFilter: PriorityFilterType;
  onFilterChange: (filter: PriorityFilterType) => void;
}

const PriorityFilter: React.FC<PriorityFilterProps> = ({
  currentFilter,
  onFilterChange,
}) => {
  const filters: PriorityFilterType[] = [
    "all",
    "low",
    "medium",
    "high",
    "urgent",
  ];

  const getFilterLabel = (filter: PriorityFilterType): string => {
    if (filter === "all") return "All Priorities";
    return filter.charAt(0).toUpperCase() + filter.slice(1);
  };

  return (
    <div className="relative inline-block">
      <label className="block text-xs font-medium text-gray-600 mb-1">
        <Filter className="w-3 h-3 inline mr-1" />
        Filter by Priority
      </label>
      <select
        value={currentFilter}
        onChange={(e) => onFilterChange(e.target.value as PriorityFilterType)}
        className="w-full px-4 py-2 bg-white border border-gray-300 rounded-lg text-sm font-medium text-gray-700 hover:border-gray-400 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent cursor-pointer"
      >
        {filters.map((filter) => (
          <option key={filter} value={filter}>
            {getFilterLabel(filter)}
          </option>
        ))}
      </select>
    </div>
  );
};

export default PriorityFilter;

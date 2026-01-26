// src/utils/aggregations.ts

import { Email, HourlyData, MonthlyData } from "../types/analytics";

export const aggregateByHour = (emails: Email[]): HourlyData[] => {
  const today = new Date();
  today.setHours(0, 0, 0, 0);

  // Initialize all 24 hours with count 0
  const hourCounts: Record<number, number> = {};
  for (let i = 0; i < 24; i++) {
    hourCounts[i] = 0;
  }

  // Count completed emails processed today
  emails
    .filter((email) => email.status === "COMPLETED" && email.processed_at)
    .forEach((email) => {
      const processedDate = new Date(email.processed_at!);
      const emailDay = new Date(processedDate);
      emailDay.setHours(0, 0, 0, 0);

      // Only count if processed today
      if (emailDay.getTime() === today.getTime()) {
        const hour = processedDate.getHours();
        hourCounts[hour]++;
      }
    });

  return Object.entries(hourCounts).map(([hour, count]) => ({
    hour: parseInt(hour),
    count,
  }));
};

export const aggregateByMonth = (emails: Email[]): MonthlyData[] => {
  const monthCounts: Record<string, number> = {};

  // Count completed emails by month
  emails
    .filter((email) => email.status === "COMPLETED" && email.processed_at)
    .forEach((email) => {
      const processedDate = new Date(email.processed_at!);
      const monthKey = `${processedDate.getFullYear()}-${String(processedDate.getMonth() + 1).padStart(2, "0")}`;
      monthCounts[monthKey] = (monthCounts[monthKey] || 0) + 1;
    });

  // Convert to array and sort chronologically
  return Object.entries(monthCounts)
    .map(([month, count]) => ({ month, count }))
    .sort((a, b) => a.month.localeCompare(b.month));
};

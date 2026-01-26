// src/pages/Dashboard.tsx

import React, { useState, useEffect } from "react";
import { DashboardStats, TurnaroundTrend, Email } from "../types/analytics";
import { analyticsAPI } from "../api/analytics";
import { KPICards } from "../components/KPICards";
import { HourlyProcessedChart } from "../components/HourlyProcessedChart";
import { MonthlyProcessedChart } from "../components/MonthlyProcessedChart";
import { TurnaroundTrendChart } from "../components/TurnaroundTrendChart";
import { CategoryDistributionChart } from "../components/CategoryDistributionChart";
import { PriorityDistributionChart } from "../components/PriorityDistributionChart";

export const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<DashboardStats | null>(null);
  const [trends, setTrends] = useState<TurnaroundTrend[]>([]);
  const [emails, setEmails] = useState<Email[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        setLoading(true);

        // Fetch all data independently, catching individual errors
        const [statsResult, trendsResult, emailsResult] =
          await Promise.allSettled([
            analyticsAPI.getDashboardStats(),
            analyticsAPI.getTrends(30),
            analyticsAPI.getEmails(1000),
          ]);

        // Handle stats
        if (statsResult.status === "fulfilled") {
          setStats(statsResult.value);
        } else {
          console.error("Failed to fetch stats:", statsResult.reason);
        }

        // Handle trends
        if (trendsResult.status === "fulfilled") {
          setTrends(trendsResult.value);
        } else {
          console.error("Failed to fetch trends:", trendsResult.reason);
        }

        // Handle emails
        if (emailsResult.status === "fulfilled") {
          setEmails(emailsResult.value.items);
        } else {
          console.error("Failed to fetch emails:", emailsResult.reason);
        }

        // Set error only if ALL requests failed
        const allFailed =
          statsResult.status === "rejected" &&
          trendsResult.status === "rejected" &&
          emailsResult.status === "rejected";

        if (allFailed) {
          setError(
            "Unable to connect to the server. Displaying empty dashboard.",
          );
        }
      } catch (err) {
        setError(
          err instanceof Error ? err.message : "An unexpected error occurred",
        );
        console.error("Error fetching dashboard data:", err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-50">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500 mx-auto mb-4"></div>
          <p className="text-gray-600">Loading dashboard...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-gray-50 p-6">
        <div className="max-w-7xl mx-auto">
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
            <div className="flex items-start">
              <svg
                className="w-5 h-5 text-yellow-600 mt-0.5 mr-3"
                fill="currentColor"
                viewBox="0 0 20 20"
              >
                <path
                  fillRule="evenodd"
                  d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                  clipRule="evenodd"
                />
              </svg>
              <div>
                <h3 className="text-yellow-800 font-semibold">
                  Connection Issue
                </h3>
                <p className="text-yellow-700 text-sm mt-1">{error}</p>
              </div>
            </div>
          </div>

          <h1 className="text-3xl font-bold text-gray-800 mb-6">
            Email Analytics Dashboard
          </h1>

          <div className="bg-white rounded-lg shadow p-8 text-center text-gray-500">
            <svg
              className="w-16 h-16 mx-auto mb-4 text-gray-300"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
            >
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
              />
            </svg>
            <p className="text-lg">No data available</p>
            <p className="text-sm mt-2">
              Please check your server connection and try refreshing the page.
            </p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 p-6">
      <div className="max-w-7xl mx-auto">
        {error && (
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4 mb-6">
            <div className="flex items-start">
              <svg
                className="w-5 h-5 text-yellow-600 mt-0.5 mr-3 flex-shrink-0"
                fill="currentColor"
                viewBox="0 0 20 20"
              >
                <path
                  fillRule="evenodd"
                  d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                  clipRule="evenodd"
                />
              </svg>
              <div>
                <h3 className="text-yellow-800 font-semibold">
                  Partial Data Available
                </h3>
                <p className="text-yellow-700 text-sm mt-1">{error}</p>
              </div>
            </div>
          </div>
        )}

        <h1 className="text-3xl font-bold text-gray-800 mb-6">
          Email Analytics Dashboard
        </h1>

        <KPICards stats={stats} />

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-6">
          <HourlyProcessedChart emails={emails} />
          <MonthlyProcessedChart emails={emails} />
        </div>

        <div className="mb-6">
          <TurnaroundTrendChart trends={trends} />
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {stats && (
            <CategoryDistributionChart
              distribution={stats.category_distribution}
            />
          )}
          {stats &&
            (() => {
              const { priority_distribution } = stats;
              return (
                <PriorityDistributionChart
                  distribution={priority_distribution}
                />
              );
            })()}
        </div>
      </div>
    </div>
  );
};

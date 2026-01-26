// src/api/analytics.ts

import {
  DashboardStats,
  TurnaroundTrend,
  EmailListResponse,
} from "../types/analytics";

const API_BASE_URL = "http://localhost:8002";

export const analyticsAPI = {
  getDashboardStats: async (): Promise<DashboardStats> => {
    const response = await fetch(`${API_BASE_URL}/api/analytics/dashboard`);
    if (!response.ok) {
      throw new Error(
        `Failed to fetch dashboard stats: ${response.statusText}`,
      );
    }
    return response.json();
  },

  getTrends: async (days: number = 30): Promise<TurnaroundTrend[]> => {
    const response = await fetch(
      `${API_BASE_URL}/api/analytics/trends?days=${days}`,
    );
    if (!response.ok) {
      throw new Error(`Failed to fetch trends: ${response.statusText}`);
    }
    return response.json();
  },

  getEmails: async (limit: number = 1000): Promise<EmailListResponse> => {
    const response = await fetch(`${API_BASE_URL}/api/emails?limit=${limit}`);
    if (!response.ok) {
      throw new Error(`Failed to fetch emails: ${response.statusText}`);
    }
    return response.json();
  },
};

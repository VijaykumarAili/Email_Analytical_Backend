// src/api/analytics.ts

import {
  DashboardStats,
  TurnaroundTrend,
  EmailListResponse,
} from "../types/analytics";

const API_BASE_URL = "http://localhost:8002";

export const analyticsAPI = {
  /**
   * Get dashboard statistics
   * GET /api/analytics/dashboard
   */
  getDashboardStats: async (): Promise<DashboardStats> => {
    const response = await fetch(`${API_BASE_URL}/api/analytics/dashboard`);
    if (!response.ok) {
      throw new Error(
        `Failed to fetch dashboard stats: ${response.statusText}`,
      );
    }
    return response.json();
  },

  /**
   * Get turnaround time trends for specified days
   * GET /api/analytics/trends?days=30
   */
  getTrends: async (days: number = 30): Promise<TurnaroundTrend[]> => {
    const response = await fetch(
      `${API_BASE_URL}/api/analytics/trends?days=${days}`,
    );
    if (!response.ok) {
      throw new Error(`Failed to fetch trends: ${response.statusText}`);
    }
    return response.json();
  },

  /**
   * Get all emails for analytics
   * GET /api/emails?limit=1000
   */
  getEmails: async (limit: number = 1000): Promise<EmailListResponse> => {
    const response = await fetch(`${API_BASE_URL}/api/emails?limit=${limit}`);
    if (!response.ok) {
      throw new Error(`Failed to fetch emails: ${response.statusText}`);
    }
    return response.json();
  },

  /**
   * Get agent performance statistics
   * GET /api/analytics/agent-stats
   */
  getAgentStats: async (): Promise<any> => {
    const response = await fetch(`${API_BASE_URL}/api/analytics/agent-stats`);
    if (!response.ok) {
      throw new Error(`Failed to fetch agent stats: ${response.statusText}`);
    }
    return response.json();
  },
};
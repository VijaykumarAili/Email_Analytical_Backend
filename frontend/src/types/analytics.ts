// src/types/analytics.ts

export interface DashboardStats {
  total_emails: number;
  processed_emails: number;
  pending_emails: number;
  failed_emails: number;
  avg_processing_time_ms: number;
  category_distribution: Array<{ category: string; email_count: number }>;
  priority_distribution: Array<{ priority: string; email_count: number }>;
}

export interface TurnaroundTrend {
  date: string;
  avg_processing_time_ms: number;
  email_count: number;
}

export interface Email {
  id: number;
  subject: string;
  body: string;
  sender_email: string;
  status: "PENDING" | "PROCESSING" | "COMPLETED" | "FAILED";
  received_at: string;
  processed_at: string | null;
  category?: string;
  priority?: string;
  category_confidence?: number;
  priority_score?: number;
}

export interface EmailListResponse {
  items: Email[];
  total: number;
}

export interface HourlyData {
  hour: number;
  count: number;
}

export interface MonthlyData {
  month: string;
  count: number;
}

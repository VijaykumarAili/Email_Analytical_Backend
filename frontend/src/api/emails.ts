// src/api/emails.ts

import { Email } from "../types/types";

const API_BASE_URL = "http://localhost:8002";

export interface EmailListResponse {
  total: number;
  page: number;
  page_size: number;
  emails: Email[];
}

export const emailAPI = {
  /**
   * Fetch all emails from backend
   */
  getEmails: async (limit: number = 500): Promise<Email[]> => {
    const response = await fetch(`${API_BASE_URL}/api/emails?limit=${limit}`);
    if (!response.ok) {
      throw new Error(`Failed to fetch emails: ${response.statusText}`);
    }
    const data: EmailListResponse = await response.json();
    return data.emails;
  },

  /**
   * Reprocess a single email through the pipeline
   */
  reprocessEmail: async (emailId: number): Promise<void> => {
    const response = await fetch(
      `${API_BASE_URL}/api/emails/${emailId}/reprocess`,
      {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
      },
    );
    if (!response.ok) {
      throw new Error(`Failed to reprocess email: ${response.statusText}`);
    }
    return response.json();
  },

  /**
   * Send an email (mark response as approved and send)
   */
  sendEmail: async (emailId: number): Promise<void> => {
    const response = await fetch(`${API_BASE_URL}/api/emails/${emailId}/send`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
    });
    if (!response.ok) {
      throw new Error(`Failed to send email: ${response.statusText}`);
    }
    return response.json();
  },
};

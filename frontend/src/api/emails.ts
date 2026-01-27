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
   * Fetch all emails with pagination
   * GET /api/emails?limit=500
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
   * Get a single email by ID
   * GET /api/emails/{email_id}
   */
  getEmailById: async (emailId: number): Promise<Email> => {
    const response = await fetch(`${API_BASE_URL}/api/emails/${emailId}`);
    if (!response.ok) {
      throw new Error(`Failed to fetch email: ${response.statusText}`);
    }
    return response.json();
  },

  /**
   * Create a new email
   * POST /api/emails
   */
  createEmail: async (
    subject: string,
    body: string,
    senderEmail: string,
  ): Promise<Email> => {
    const response = await fetch(`${API_BASE_URL}/api/emails`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        subject,
        body,
        sender_email: senderEmail,
      }),
    });
    if (!response.ok) {
      throw new Error(`Failed to create email: ${response.statusText}`);
    }
    return response.json();
  },

  /**
   * Create multiple emails in batch
   * POST /api/emails/batch
   */
  createEmailBatch: async (emails: Array<{
    subject: string;
    body: string;
    sender_email: string;
  }>): Promise<Email[]> => {
    const response = await fetch(`${API_BASE_URL}/api/emails/batch`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ emails }),
    });
    if (!response.ok) {
      throw new Error(`Failed to create email batch: ${response.statusText}`);
    }
    return response.json();
  },

  /**
   * Reprocess a single email through the pipeline
   * POST /api/emails/{email_id}/reprocess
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
   * Approve a generated response (marks as approved and ready to send)
   * POST /api/responses/approve
   */
  approveResponse: async (
    emailId: number,
    modifiedResponse?: string,
  ): Promise<void> => {
    const response = await fetch(`${API_BASE_URL}/api/responses/approve`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email_id: emailId,
        is_approved: true,
        reviewed_by: "user",
        modified_response: modifiedResponse,
      }),
    });
    if (!response.ok) {
      throw new Error(`Failed to approve response: ${response.statusText}`);
    }
    return response.json();
  },

  /**
   * Add feedback/correction for model learning
   * POST /api/feedback
   */
  addFeedback: async (
    emailId: number,
    correctionType: string,
    originalValue: string,
    correctedValue: string,
  ): Promise<void> => {
    const response = await fetch(`${API_BASE_URL}/api/feedback`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email_id: emailId,
        correction_type: correctionType,
        original_value: originalValue,
        corrected_value: correctedValue,
        corrected_by: "user",
      }),
    });
    if (!response.ok) {
      throw new Error(`Failed to add feedback: ${response.statusText}`);
    }
    return response.json();
  },

  /**
   * Send an email (approves and marks as ready to send)
   * POST /api/responses/approve
   */
  sendEmail: async (emailId: number): Promise<void> => {
    const response = await fetch(`${API_BASE_URL}/api/responses/approve`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({
        email_id: emailId,
        is_approved: true,
        reviewed_by: "user",
      }),
    });
    if (!response.ok) {
      throw new Error(`Failed to send email: ${response.statusText}`);
    }
    return response.json();
  },
};
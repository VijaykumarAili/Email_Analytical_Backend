// ────────────────────────────────────────────
// TYPE DEFINITIONS
// ────────────────────────────────────────────

export type Department = "business" | "service" | "commercial";
export type Priority = "low" | "medium" | "high" | "urgent";
export type Status = "pending" | "processing" | "completed" | "failed";

export interface EmailResponse {
  response_text: string;
  is_approved: boolean | null;
}

export interface Email {
  id: number;
  sender_email: string;
  subject: string;
  department: Department;
  category: string;
  category_confidence: number;
  priority: Priority;
  status: Status;
  response: EmailResponse | null;
}

export interface EmailSendState {
  hasDraft: boolean;
  canSend: boolean;
  disabledReason: string | null;
}

export type PriorityFilter = "all" | Priority;

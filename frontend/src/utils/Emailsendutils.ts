// src/utils/emailSendUtils.ts

import { Email, EmailSendState } from "../types/types";

/**
 * Determines if an email has a draft and can be sent
 * This is the single source of truth for send button logic
 */
export function determineEmailSendState(email: Email): EmailSendState {
  // Rule 1: Draft exists if response is present with non-empty text
  const hasDraft = !!(
    email.response &&
    email.response.response_text &&
    email.response.response_text.trim().length > 0
  );

  // Rule 2: Can send only if draft exists AND status is completed
  const canSend = hasDraft && email.status === "completed";

  // Rule 3: Determine disabled reason
  let disabledReason: string | null = null;

  if (!hasDraft) {
    disabledReason = "Auto-draft not generated yet";
  } else if (email.status === "pending") {
    disabledReason = "Email is pending processing";
  } else if (email.status === "processing") {
    disabledReason = "Draft is being generated";
  } else if (email.status === "failed") {
    disabledReason = "Processing failed";
  }

  return {
    hasDraft,
    canSend,
    disabledReason,
  };
}

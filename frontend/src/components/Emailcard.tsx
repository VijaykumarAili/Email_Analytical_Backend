import React, { useState } from "react";
import { Send, Loader, CheckCircle, Clock, AlertCircle } from "lucide-react";
import { Email, Department, Priority, Status } from "../types/types";
import { determineEmailVisibility } from "../utils/utils";

// ────────────────────────────────────────────
// EMAIL CARD COMPONENT
// ────────────────────────────────────────────

interface EmailCardProps {
  email: Email;
  currentDepartment: Department;
  onSend: (emailId: number) => Promise<void>;
}

const EmailCard: React.FC<EmailCardProps> = ({
  email,
  currentDepartment,
  onSend,
}) => {
  const [isSending, setIsSending] = useState(false);
  const [hasSent, setHasSent] = useState(false);
  const [sendError, setSendError] = useState<string | null>(null);

  const visibility = determineEmailVisibility(email, currentDepartment);

  if (!visibility.showEmail) {
    return null;
  }

  const handleSend = async () => {
    if (!visibility.canSend || isSending || hasSent) return;

    setIsSending(true);
    setSendError(null);

    try {
      await onSend(email.id);
      setHasSent(true);
    } catch (error) {
      console.error("Failed to send email:", error);
      setSendError("Failed to send. Please try again.");
    } finally {
      setIsSending(false);
    }
  };

  const getPriorityColor = (priority: Priority) => {
    switch (priority) {
      case "urgent":
        return "bg-red-100 text-red-800 border-red-200";
      case "high":
        return "bg-orange-100 text-orange-800 border-orange-200";
      case "medium":
        return "bg-yellow-100 text-yellow-800 border-yellow-200";
      case "low":
        return "bg-green-100 text-green-800 border-green-200";
    }
  };

  const getStatusIcon = (status: Status) => {
    switch (status) {
      case "completed":
        return <CheckCircle className="w-5 h-5 text-green-600" />;
      case "processing":
        return <Loader className="w-5 h-5 text-blue-600 animate-spin" />;
      case "failed":
        return <AlertCircle className="w-5 h-5 text-red-600" />;
      case "pending":
        return <Clock className="w-5 h-5 text-gray-600" />;
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6 hover:shadow-md transition-shadow">
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">
            {email.subject}
          </h3>
          <div className="flex items-center space-x-3 text-sm text-gray-600">
            <span className="flex items-center">
              <span className="font-medium">From:</span>
              <span className="ml-1">{email.sender_email}</span>
            </span>
          </div>
          <div className="flex items-center space-x-3 text-xs text-gray-500 mt-2">
            <span>
              <span className="font-medium">Category:</span> {email.category}
            </span>
            <span>
              <span className="font-medium">Confidence:</span>{" "}
              {(email.category_confidence * 100).toFixed(0)}%
            </span>
          </div>
        </div>
        <div className="flex items-center space-x-2 ml-4">
          <span
            className={`px-3 py-1 rounded-full text-xs font-medium border ${getPriorityColor(email.priority)}`}
          >
            {email.priority.toUpperCase()}
          </span>
          {getStatusIcon(email.status)}
        </div>
      </div>

      {/* Draft Section */}
      <div className="border-t border-gray-200 pt-4">
        <div className="flex items-center justify-between mb-2">
          <h4 className="text-sm font-semibold text-gray-900">
            Auto-Generated Draft
          </h4>
          {!visibility.hasDraft && (
            <span className="text-xs text-gray-500 italic">
              Draft not generated yet
            </span>
          )}
        </div>

        {visibility.hasDraft ? (
          <div className="bg-gray-50 rounded-lg p-4 mb-4">
            <p className="text-sm text-gray-700 whitespace-pre-wrap">
              {email.response!.response_text}
            </p>
          </div>
        ) : (
          <div className="bg-gray-50 rounded-lg p-4 mb-4 flex items-center justify-center">
            <div className="text-center py-4">
              <Clock className="w-8 h-8 text-gray-400 mx-auto mb-2" />
              <p className="text-sm text-gray-500">
                Waiting for draft generation...
              </p>
            </div>
          </div>
        )}

        {/* Send Button */}
        <div className="flex items-center justify-between">
          <div className="text-xs text-gray-500">
            {visibility.disabledReason && !sendError && !hasSent && (
              <span className="flex items-center">
                <AlertCircle className="w-3 h-3 mr-1" />
                {visibility.disabledReason}
              </span>
            )}
            {sendError && (
              <span className="flex items-center text-red-600">
                <AlertCircle className="w-3 h-3 mr-1" />
                {sendError}
              </span>
            )}
            {hasSent && (
              <span className="flex items-center text-green-600">
                <CheckCircle className="w-3 h-3 mr-1" />
                Sent successfully
              </span>
            )}
          </div>
          <button
            onClick={handleSend}
            disabled={!visibility.canSend || isSending || hasSent}
            className={`px-4 py-2 rounded-lg font-medium text-sm flex items-center space-x-2 transition-colors ${
              visibility.canSend && !hasSent
                ? "bg-blue-600 text-white hover:bg-blue-700"
                : "bg-gray-300 text-gray-500 cursor-not-allowed"
            }`}
          >
            {isSending ? (
              <>
                <Loader className="w-4 h-4 animate-spin" />
                <span>Sending...</span>
              </>
            ) : hasSent ? (
              <>
                <CheckCircle className="w-4 h-4" />
                <span>Sent</span>
              </>
            ) : (
              <>
                <Send className="w-4 h-4" />
                <span>{visibility.sendButtonLabel}</span>
              </>
            )}
          </button>
        </div>
      </div>
    </div>
  );
};

export default EmailCard;

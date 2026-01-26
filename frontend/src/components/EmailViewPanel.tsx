import React, { useState } from "react";
import { X, Send, Loader, CheckCircle, AlertCircle, Clock } from "lucide-react";
import { Email, Priority, Status } from "../types/types";
import { determineEmailSendState } from "../utils/utils";

// ────────────────────────────────────────────
// EMAIL VIEW PANEL COMPONENT
// ────────────────────────────────────────────

interface EmailViewPanelProps {
  email: Email | null;
  onClose: () => void;
  onSend: (emailId: number) => Promise<void>;
}

const EmailViewPanel: React.FC<EmailViewPanelProps> = ({
  email,
  onClose,
  onSend,
}) => {
  const [isSending, setIsSending] = useState(false);
  const [hasSent, setHasSent] = useState(false);
  const [sendError, setSendError] = useState<string | null>(null);

  if (!email) return null;

  const sendState = determineEmailSendState(email);

  const handleSend = async () => {
    if (!sendState.canSend || isSending || hasSent) return;

    setIsSending(true);
    setSendError(null);

    try {
      await onSend(email.id);
      setHasSent(true);

      // Close panel after 1.5 seconds on successful send
      setTimeout(() => {
        onClose();
      }, 1500);
    } catch (error) {
      console.error("Failed to send email:", error);
      setSendError("Failed to send. Please try again.");
    } finally {
      setIsSending(false);
    }
  };

  const getPriorityColor = (priority: Priority): string => {
    switch (priority) {
      case "urgent":
        return "bg-red-100 text-red-800 border-red-300";
      case "high":
        return "bg-orange-100 text-orange-800 border-orange-300";
      case "medium":
        return "bg-yellow-100 text-yellow-800 border-yellow-300";
      case "low":
        return "bg-green-100 text-green-800 border-green-300";
    }
  };

  const getStatusBadge = (status: Status) => {
    switch (status) {
      case "completed":
        return (
          <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800 border border-green-300">
            <CheckCircle className="w-3 h-3 mr-1" />
            Completed
          </span>
        );
      case "processing":
        return (
          <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-blue-100 text-blue-800 border border-blue-300">
            <Loader className="w-3 h-3 mr-1 animate-spin" />
            Processing
          </span>
        );
      case "pending":
        return (
          <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-yellow-100 text-yellow-800 border border-yellow-300">
            <Clock className="w-3 h-3 mr-1" />
            Pending
          </span>
        );
      case "failed":
        return (
          <span className="inline-flex items-center px-3 py-1 rounded-full text-xs font-medium bg-red-100 text-red-800 border border-red-300">
            <AlertCircle className="w-3 h-3 mr-1" />
            Failed
          </span>
        );
    }
  };

  const formatConfidence = (confidence: number): string => {
    return `${(confidence * 100).toFixed(0)}%`;
  };

  return (
    <>
      {/* Overlay */}
      <div
        className="fixed inset-0 bg-black bg-opacity-50 z-40"
        onClick={onClose}
      />

      {/* Side Panel */}
      <div className="fixed right-0 top-0 h-full w-full max-w-2xl bg-white shadow-2xl z-50 overflow-y-auto">
        <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 flex items-center justify-between">
          <h2 className="text-xl font-semibold text-gray-900">Email Details</h2>
          <button
            onClick={onClose}
            className="p-2 hover:bg-gray-100 rounded-lg transition-colors"
          >
            <X className="w-5 h-5 text-gray-500" />
          </button>
        </div>

        <div className="p-6 space-y-6">
          {/* Email Information */}
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-1">
                Sender Email
              </label>
              <div className="text-base text-gray-900">
                {email.sender_email}
              </div>
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-1">
                Subject
              </label>
              <div className="text-base text-gray-900">{email.subject}</div>
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-1">
                Classification Topic
              </label>
              <div className="text-base text-gray-900">{email.category}</div>
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-700 mb-1">
                Confidence Metric
              </label>
              <div className="text-base text-gray-900">
                {formatConfidence(email.category_confidence)}
              </div>
            </div>

            <div className="flex items-center space-x-4">
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-1">
                  Priority Level
                </label>
                <span
                  className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium border ${getPriorityColor(
                    email.priority,
                  )}`}
                >
                  {email.priority.toUpperCase()}
                </span>
              </div>
              <div>
                <label className="block text-sm font-semibold text-gray-700 mb-1">
                  Status
                </label>
                {getStatusBadge(email.status)}
              </div>
            </div>
          </div>

          {/* Auto-Generated Draft */}
          <div className="border-t border-gray-200 pt-6">
            <label className="block text-sm font-semibold text-gray-700 mb-3">
              Auto-Generated Draft
            </label>

            {sendState.hasDraft ? (
              <div className="bg-gray-50 rounded-lg p-4 border border-gray-200">
                <p className="text-sm text-gray-900 whitespace-pre-wrap leading-relaxed">
                  {email.response!.response_text}
                </p>
              </div>
            ) : (
              <div className="bg-gray-50 rounded-lg p-6 border border-gray-200 flex items-center justify-center">
                <div className="text-center">
                  <Clock className="w-10 h-10 text-gray-400 mx-auto mb-2" />
                  <p className="text-sm text-gray-600">
                    Auto-draft not generated yet
                  </p>
                </div>
              </div>
            )}
          </div>

          {/* Send Button Section */}
          <div className="border-t border-gray-200 pt-6">
            <div className="flex items-center justify-between">
              <div className="text-sm text-gray-600">
                {sendState.disabledReason && !sendError && !hasSent && (
                  <span className="flex items-center text-amber-700">
                    <AlertCircle className="w-4 h-4 mr-2" />
                    {sendState.disabledReason}
                  </span>
                )}
                {sendError && (
                  <span className="flex items-center text-red-700">
                    <AlertCircle className="w-4 h-4 mr-2" />
                    {sendError}
                  </span>
                )}
                {hasSent && (
                  <span className="flex items-center text-green-700 font-medium">
                    <CheckCircle className="w-4 h-4 mr-2" />
                    Email sent successfully
                  </span>
                )}
              </div>

              <button
                onClick={handleSend}
                disabled={!sendState.canSend || isSending || hasSent}
                className={`px-6 py-3 rounded-lg font-medium text-sm flex items-center space-x-2 transition-colors ${
                  sendState.canSend && !hasSent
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
                    <span>Send</span>
                  </>
                )}
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  );
};

export default EmailViewPanel;

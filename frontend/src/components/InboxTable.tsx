import React from "react";
import { Email, Priority } from "../types/types";
import { Eye } from "lucide-react";

// ────────────────────────────────────────────
// INBOX TABLE COMPONENT
// ────────────────────────────────────────────

interface InboxTableProps {
  emails: Email[];
  onViewEmail: (email: Email) => void;
}

const InboxTable: React.FC<InboxTableProps> = ({ emails, onViewEmail }) => {
  // Added a default case and handled null/undefined priority
  const getPriorityColor = (priority: Priority): string => {
    if (!priority) return "bg-gray-100 text-gray-800 border-gray-300";
    
    switch (priority.toLowerCase()) {
      case "urgent":
        return "bg-red-100 text-red-800 border-red-300";
      case "high":
        return "bg-orange-100 text-orange-800 border-orange-300";
      case "medium":
        return "bg-yellow-100 text-yellow-800 border-yellow-300";
      case "low":
        return "bg-green-100 text-green-800 border-green-300";
      default:
        return "bg-gray-100 text-gray-800 border-gray-300";
    }
  };

  // Added safety check for null/undefined confidence
  const formatConfidence = (confidence: number): string => {
    if (confidence === null || confidence === undefined) return "0%";
    return `${(confidence * 100).toFixed(0)}%`;
  };

  if (emails.length === 0) {
    return (
      <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
        <p className="text-gray-500 text-lg">
          No emails match the current filter
        </p>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg border border-gray-200 overflow-hidden">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-gray-50 border-b border-gray-200">
            <tr>
              <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                Sender Email
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                Classification Topic
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                Confidence Metric
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-gray-700 uppercase tracking-wider">
                Priority Level
              </th>
              <th className="px-6 py-4 text-center text-xs font-semibold text-gray-700 uppercase tracking-wider">
                View
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-200">
            {emails.map((email) => (
              <tr key={email.id} className="hover:bg-gray-50 transition-colors">
                <td className="px-6 py-4">
                  <div className="text-sm font-medium text-gray-900">
                    {email.sender_email || "No Email Provided"}
                  </div>
                  <div className="text-xs text-gray-500 mt-1">
                    {email.subject || "(No Subject)"}
                  </div>
                </td>
                <td className="px-6 py-4">
                  <div className="text-sm text-gray-900">
                    {email.category || "Uncategorized"}
                  </div>
                </td>
                <td className="px-6 py-4">
                  <div className="text-sm text-gray-900">
                    {formatConfidence(email.category_confidence)}
                  </div>
                </td>
                <td className="px-6 py-4">
                  <span
                    className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-medium border ${getPriorityColor(
                      email.priority
                    )}`}
                  >
                    {/* Fixed the crash: added optional chaining and fallback */}
                    {email.priority?.toUpperCase() || "PENDING"}
                  </span>
                </td>
                <td className="px-6 py-4 text-center">
                  <button
                    onClick={() => onViewEmail(email)}
                    className="inline-flex items-center px-4 py-2 bg-blue-600 text-white text-sm font-medium rounded-lg hover:bg-blue-700 transition-colors"
                  >
                    <Eye className="w-4 h-4 mr-2" />
                    View
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

export default InboxTable;
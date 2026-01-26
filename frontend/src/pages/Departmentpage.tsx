import React, { useEffect, useState } from "react";
import { useParams, Navigate } from "react-router-dom";
import { Briefcase, Headphones, TrendingUp, RefreshCw } from "lucide-react";

import {
  Department,
  Email,
  PriorityFilter as PriorityFilterType,
} from "../types/types";

import { emailAPI } from "../api/emails";
import { normalizeEmailDepartment } from "../utils/departmentMapper";
import PriorityFilter from "../components/PriorityFilter";
import InboxTable from "../components/InboxTable";
import EmailViewPanel from "../components/EmailViewPanel";

// ────────────────────────────────────────────
// DEPARTMENT CONFIG MAP
// ────────────────────────────────────────────

const DEPARTMENT_CONFIG: Record<
  Department,
  {
    icon: React.ElementType;
    title: string;
    description: string;
    bgColor: string;
    textColor: string;
  }
> = {
  business: {
    icon: Briefcase,
    title: "Business Intelligence",
    description:
      "Strategic planning, financial oversight, and executive communications",
    bgColor: "bg-blue-100",
    textColor: "text-blue-600",
  },
  service: {
    icon: Headphones,
    title: "Service Operations",
    description: "Customer support, technical assistance, and service requests",
    bgColor: "bg-indigo-100",
    textColor: "text-indigo-600",
  },
  commercial: {
    icon: TrendingUp,
    title: "Commercial Intelligence",
    description: "Sales, partnerships, and client relationship management",
    bgColor: "bg-purple-100",
    textColor: "text-purple-600",
  },
};

// ────────────────────────────────────────────
// COMPONENT
// ────────────────────────────────────────────

const DepartmentPage: React.FC = () => {
  const { department } = useParams<{ department: Department }>();

  // Guard: invalid route
  if (!department || !(department in DEPARTMENT_CONFIG)) {
    return <Navigate to="/department/business" replace />;
  }

  const config = DEPARTMENT_CONFIG[department];
  const Icon = config.icon;

  const [emails, setEmails] = useState<Email[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [priorityFilter, setPriorityFilter] =
    useState<PriorityFilterType>("all");
  const [selectedEmail, setSelectedEmail] = useState<Email | null>(null);
  const [isRefreshing, setIsRefreshing] = useState(false);

  // Fetch emails from backend
  const fetchEmails = async () => {
    try {
      setError(null);
      const fetchedEmails = await emailAPI.getEmails();

      // Normalize emails to include department from routing
      const normalized = fetchedEmails.map(normalizeEmailDepartment);

      setEmails(normalized);
    } catch (err) {
      console.error("Failed to fetch emails:", err);
      setError("Failed to load emails. Please try again.");
    } finally {
      setLoading(false);
      setIsRefreshing(false);
    }
  };

  // Initial fetch when component mounts or department changes
  useEffect(() => {
    setLoading(true);
    fetchEmails();
  }, [department]);

  // Auto-refresh every 5 seconds to catch processing status changes
  useEffect(() => {
    const interval = setInterval(() => {
      fetchEmails();
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  // Manual refresh handler
  const handleRefresh = () => {
    setIsRefreshing(true);
    fetchEmails();
  };

  // Send email handler
  const handleSendEmail = async (emailId: number) => {
    try {
      await emailAPI.sendEmail(emailId);

      // Refresh emails to get updated status
      await fetchEmails();

      // Close the panel if it's open
      if (selectedEmail && selectedEmail.id === emailId) {
        setSelectedEmail(null);
      }
    } catch (err) {
      console.error("Failed to send email:", err);
      alert("Failed to send email. Please try again.");
      throw err; // Re-throw so EmailCard/EmailViewPanel can handle UI state
    }
  };

  // Filter emails by department and priority
  const departmentEmails = emails.filter(
    (email) => email.department === department,
  );

  const filteredEmails =
    priorityFilter === "all"
      ? departmentEmails
      : departmentEmails.filter((email) => email.priority === priorityFilter);

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-6 py-8">
        {/* Header */}
        <div className="mb-8">
          <div className="flex items-center justify-between mb-3">
            <div className="flex items-center space-x-3">
              <div
                className={`w-12 h-12 ${config.bgColor} rounded-lg flex items-center justify-center ${config.textColor}`}
              >
                <Icon size={28} />
              </div>
              <div>
                <h1 className="text-3xl font-bold text-gray-900">
                  {config.title}
                </h1>
                <p className="text-gray-600 text-sm mt-1">
                  {config.description}
                </p>
              </div>
            </div>

            {/* Refresh Button */}
            <button
              onClick={handleRefresh}
              disabled={isRefreshing}
              className="flex items-center space-x-2 px-4 py-2 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors disabled:opacity-50"
            >
              <RefreshCw
                className={`w-4 h-4 ${isRefreshing ? "animate-spin" : ""}`}
              />
              <span className="text-sm font-medium">Refresh</span>
            </button>
          </div>
        </div>

        {/* Priority Filter */}
        <div className="mb-6">
          <PriorityFilter
            currentFilter={priorityFilter}
            onFilterChange={setPriorityFilter}
          />
        </div>

        {/* Stats */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <StatCard label="Total Emails" value={departmentEmails.length} />
          <StatCard
            label="Pending"
            value={
              departmentEmails.filter((e) => e.status === "pending").length
            }
            color="text-yellow-600"
          />
          <StatCard
            label="Processing"
            value={
              departmentEmails.filter((e) => e.status === "processing").length
            }
            color="text-blue-600"
          />
          <StatCard
            label="Ready to Send"
            value={
              departmentEmails.filter(
                (e) => e.status === "completed" && e.response,
              ).length
            }
            color="text-green-600"
          />
        </div>

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-6">
            <p className="text-red-800 text-sm">{error}</p>
            <button
              onClick={handleRefresh}
              className="mt-2 text-sm text-red-600 hover:text-red-700 underline"
            >
              Try again
            </button>
          </div>
        )}

        {/* Inbox */}
        {loading ? (
          <Loader />
        ) : filteredEmails.length === 0 ? (
          <EmptyState department={department} />
        ) : (
          <InboxTable emails={filteredEmails} onViewEmail={setSelectedEmail} />
        )}
      </div>

      {/* Email View Panel */}
      <EmailViewPanel
        email={selectedEmail}
        onClose={() => setSelectedEmail(null)}
        onSend={handleSendEmail}
      />
    </div>
  );
};

export default DepartmentPage;

// ────────────────────────────────────────────
// SMALL REUSABLE COMPONENTS
// ────────────────────────────────────────────

const StatCard = ({
  label,
  value,
  color = "text-gray-900",
}: {
  label: string;
  value: number;
  color?: string;
}) => (
  <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-4">
    <div className="text-sm text-gray-600 mb-1">{label}</div>
    <div className={`text-2xl font-bold ${color}`}>{value}</div>
  </div>
);

const Loader = () => (
  <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
    <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600 mx-auto"></div>
    <p className="text-gray-500 mt-4">Loading emails...</p>
  </div>
);

const EmptyState = ({ department }: { department: Department }) => (
  <div className="bg-white rounded-lg border border-gray-200 p-12 text-center">
    <div className="text-gray-400 mb-4">
      <Briefcase className="w-16 h-16 mx-auto" />
    </div>
    <h3 className="text-lg font-semibold text-gray-900 mb-2">
      No emails in {department} department
    </h3>
    <p className="text-gray-600 text-sm">
      Emails will appear here once they are routed to this department.
    </p>
  </div>
);

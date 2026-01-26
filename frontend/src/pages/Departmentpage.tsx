import React, { useEffect, useState } from "react";
import { useParams, Navigate } from "react-router-dom";
import { Briefcase, Headphones, TrendingUp } from "lucide-react";

import {
  Department,
  Email,
  PriorityFilter as PriorityFilterType,
} from "../types/types";

import { mockEmails } from "../utils/MockData";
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
  const [priorityFilter, setPriorityFilter] =
    useState<PriorityFilterType>("all");
  const [selectedEmail, setSelectedEmail] = useState<Email | null>(null);

  // Fetch emails when department changes
  useEffect(() => {
    setLoading(true);

    const timer = setTimeout(() => {
      setEmails(mockEmails);
      setLoading(false);
    }, 500);

    return () => clearTimeout(timer);
  }, [department]);

  const handleSendEmail = async (emailId: number) => {
    await new Promise((resolve) => setTimeout(resolve, 1000));
    console.log(`Sending email ${emailId} via backend API`);
  };

  // Filter emails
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
          <div className="flex items-center space-x-3 mb-3">
            <div
              className={`w-12 h-12 ${config.bgColor} rounded-lg flex items-center justify-center ${config.textColor}`}
            >
              <Icon size={28} />
            </div>
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                {config.title}
              </h1>
              <p className="text-gray-600 text-sm mt-1">{config.description}</p>
            </div>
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

        {/* Inbox */}
        {loading ? (
          <Loader />
        ) : (
          <InboxTable emails={filteredEmails} onViewEmail={setSelectedEmail} />
        )}
      </div>

      {/* Email View */}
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

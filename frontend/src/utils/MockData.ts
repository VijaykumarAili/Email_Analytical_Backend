import { Email } from "../types/types";

// ────────────────────────────────────────────
// MOCK DATA
// ────────────────────────────────────────────

export const mockEmails: Email[] = [
  // Business Department
  {
    id: 1,
    sender_email: "john.doe@company.com",
    subject: "Q4 Strategic Planning Meeting",
    department: "business",
    category: "Strategic Planning",
    category_confidence: 0.92,
    priority: "high",
    status: "completed",
    response: {
      response_text:
        "Thank you for reaching out. I have reviewed the Q4 strategic planning agenda and confirmed my availability for the meeting. I look forward to discussing our business objectives and contributing to the strategic direction.",
      is_approved: null,
    },
  },
  {
    id: 4,
    sender_email: "finance@company.com",
    subject: "Budget Approval Request",
    department: "business",
    category: "Financial Planning",
    category_confidence: 0.88,
    priority: "medium",
    status: "processing",
    response: null,
  },
  {
    id: 7,
    sender_email: "hr@company.com",
    subject: "Team Expansion Proposal",
    department: "business",
    category: "Human Resources",
    category_confidence: 0.85,
    priority: "low",
    status: "pending",
    response: null,
  },
  {
    id: 10,
    sender_email: "ceo@company.com",
    subject: "Board Meeting Agenda Review",
    department: "business",
    category: "Executive Communication",
    category_confidence: 0.95,
    priority: "urgent",
    status: "completed",
    response: {
      response_text:
        "I have reviewed the board meeting agenda and have prepared my section on Q4 performance metrics. I will be ready to present the financial overview and answer any questions from the board members.",
      is_approved: null,
    },
  },

  // Service Department
  {
    id: 2,
    sender_email: "support@customer.com",
    subject: "Technical Support Request - System Error",
    department: "service",
    category: "Technical Support",
    category_confidence: 0.96,
    priority: "urgent",
    status: "completed",
    response: {
      response_text:
        "Thank you for contacting our support team. I have escalated this issue to our technical team. They are currently investigating the 502 error and will provide a resolution within the next 2 hours. We apologize for the inconvenience.",
      is_approved: null,
    },
  },
  {
    id: 5,
    sender_email: "complaints@customer.com",
    subject: "Customer Complaint - Delivery Delay",
    department: "service",
    category: "Customer Complaint",
    category_confidence: 0.91,
    priority: "high",
    status: "completed",
    response: {
      response_text:
        "We sincerely apologize for the delay in your delivery. I have personally reviewed your case and have expedited the shipment. You should receive your order within 24 hours, and we have applied a 20% discount to your next purchase as compensation.",
      is_approved: null,
    },
  },
  {
    id: 8,
    sender_email: "feedback@customer.com",
    subject: "Product Feature Request",
    department: "service",
    category: "Feature Request",
    category_confidence: 0.79,
    priority: "low",
    status: "pending",
    response: null,
  },
  {
    id: 11,
    sender_email: "urgent@customer.com",
    subject: "Critical Account Access Issue",
    department: "service",
    category: "Account Support",
    category_confidence: 0.93,
    priority: "urgent",
    status: "processing",
    response: null,
  },

  // Commercial Department
  {
    id: 3,
    sender_email: "partnerships@prospect.com",
    subject: "New Partnership Opportunity",
    department: "commercial",
    category: "Partnership",
    category_confidence: 0.89,
    priority: "medium",
    status: "completed",
    response: {
      response_text:
        "Thank you for your interest in partnering with us. I would be delighted to schedule a call to discuss potential collaboration opportunities. Our enterprise solutions team is available next week. Please let me know your preferred time.",
      is_approved: null,
    },
  },
  {
    id: 6,
    sender_email: "sales@prospect.com",
    subject: "Sales Proposal Follow-up",
    department: "commercial",
    category: "Sales Follow-up",
    category_confidence: 0.87,
    priority: "low",
    status: "completed",
    response: {
      response_text:
        "Thank you for following up on your proposal. Our team has completed the review and we have some questions regarding pricing and implementation timeline. Would you be available for a call this Thursday to discuss further?",
      is_approved: null,
    },
  },
  {
    id: 9,
    sender_email: "enterprise@prospect.com",
    subject: "Enterprise Contract Negotiation",
    department: "commercial",
    category: "Contract Negotiation",
    category_confidence: 0.94,
    priority: "high",
    status: "completed",
    response: {
      response_text:
        "Thank you for your patience during our contract review process. I am pleased to inform you that our legal team has approved the terms. I have attached the final contract for your signature. Please let me know if you have any questions.",
      is_approved: null,
    },
  },
  {
    id: 12,
    sender_email: "vip@prospect.com",
    subject: "VIP Client Onboarding Request",
    department: "commercial",
    category: "Client Onboarding",
    category_confidence: 0.9,
    priority: "urgent",
    status: "failed",
    response: null,
  },
];

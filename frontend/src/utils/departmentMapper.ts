// src/utils/departmentMapper.ts

import { Department } from "../types/types";

/**
 * Maps backend routing department to frontend Department type
 *
 * Backend returns: "Service", "Commercial", "Business"
 * Frontend expects: "service", "commercial", "business"
 */
export const mapDepartment = (backendDept?: string): Department => {
  if (!backendDept) {
    return "business"; // Default fallback
  }

  switch (backendDept.toLowerCase()) {
    case "service":
      return "service";
    case "commercial":
      return "commercial";
    case "business":
      return "business";
    default:
      console.warn(
        `Unknown department: ${backendDept}, defaulting to business`,
      );
      return "business";
  }
};

/**
 * Normalizes a backend email to include frontend department field
 */
export const normalizeEmailDepartment = (email: any): any => {
  return {
    ...email,
    department: mapDepartment(email.routing?.department),
  };
};

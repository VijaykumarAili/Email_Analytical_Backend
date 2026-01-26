// src/layout/TopBar.tsx
import React from "react";

interface TopBarProps {
  onMenuClick: () => void;
}

export const TopBar: React.FC<TopBarProps> = ({ onMenuClick }) => {
  return (
    <header
      style={{
        position: "fixed",
        top: 0,
        left: 0,
        right: 0,
        height: "64px",
        backgroundColor: "#ffffff",
        borderBottom: "1px solid #e5e7eb",
        display: "flex",
        alignItems: "center",
        padding: "0 24px",
        zIndex: 50,
      }}
    >
      <button
        onClick={onMenuClick}
        aria-label="Open navigation menu"
        style={{
          display: window.innerWidth <= 768 ? "block" : "none",
          background: "none",
          border: "none",
          cursor: "pointer",
          padding: "8px",
          borderRadius: "6px",
          color: "#374151",
        }}
        onMouseEnter={(e) =>
          (e.currentTarget.style.backgroundColor = "#f3f4f6")
        }
        onMouseLeave={(e) =>
          (e.currentTarget.style.backgroundColor = "transparent")
        }
      >
        <svg
          width="24"
          height="24"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
        >
          <path
            strokeLinecap="round"
            strokeLinejoin="round"
            strokeWidth={2}
            d="M4 6h16M4 12h16M4 18h16"
          />
        </svg>
      </button>
      <h1
        style={{
          fontSize: "18px",
          fontWeight: 600,
          color: "#111827",
          marginLeft: window.innerWidth <= 768 ? "12px" : "0",
        }}
      >
        {/* Page title will be dynamic based on route */}
      </h1>
    </header>
  );
};

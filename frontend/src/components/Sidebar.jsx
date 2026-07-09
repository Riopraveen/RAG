import React from "react";
import { FiMessageSquare } from "react-icons/fi";

export default function Sidebar({ active, onNavigate }) {
  const items = [
    { id: "chat", label: "Chat", icon: <FiMessageSquare /> },
  ];

  return (
    <aside className="sidebar">
      <div className="sidebar-header">
        <div className="sidebar-logo">
          <img src="/logo.png" alt="Antigravity AI" />
          <div className="sidebar-brand">
            <h1>Antigravity AI</h1>
            <span>Enterprise RAG</span>
          </div>
        </div>
      </div>

      <div className="sidebar-divider" />

      <nav className="sidebar-nav">
        {items.map((item) => (
          <button
            key={item.id}
            id={`nav-${item.id}`}
            className={`nav-item ${active === item.id ? "active" : ""}`}
            onClick={() => onNavigate(item.id)}
          >
            <span className="nav-icon">{item.icon}</span>
            <span className="nav-label">{item.label}</span>
          </button>
        ))}
      </nav>

      <div className="sidebar-footer">
        <div className="sidebar-version">
          <span className="version-dot" />
          <span className="version-text">v1.0 · Online</span>
        </div>
      </div>
    </aside>
  );
}

import React from "react";
import "./Sidebar.css";

export default function Sidebar({ node, onClose }) {
  if (!node) return null;

  return (
    <div className="sidebar">
      <div className="sidebar-header">
        <h2>fn: {node.data.label}</h2>
        <button onClick={onClose} className="close-btn">
          ×
        </button>
      </div>

      <div className="sidebar-content">
        <div className="section">
          <h3>🤖 AI Analysis</h3>
          <p>
            <strong>Summary:</strong> {node.data.summary}
          </p>
          <p className="warning">
            <strong>⚠️ Warning:</strong> {node.data.warning}
          </p>
        </div>

        <div className="section">
          <h3>📝 Source Code</h3>
          <pre className="code-block">
            <code>{node.data.code}</code>
          </pre>
        </div>
      </div>
    </div>
  );
}

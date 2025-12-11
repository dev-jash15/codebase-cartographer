import { Handle, Position } from "reactflow";
import "./CodeNode.css"; // Import CSS for styling

export default function CodeNode({ data }) {
  const { label, summary, warning } = data;

  return (
    <div className="code-node">
      {/* 🔴 Handles define where edges connect */}
      <Handle type="target" position={Position.Top} />

      <div className="node-header">
        <span className="node-label">💻 {label}</span>
      </div>

      <div className="node-content">
        {/* 🟢 AI Summary */}
        <p className="summary-text">**Summary:** {summary}</p>

        {/* ⚠️ AI Warning (Highlighting the "Cartographer" value) */}
        <p className="warning-text">**Warning:** {warning}</p>

        {/* The full code snippet is stored in 'data.code' 
          We can display it on a modal/sidebar later. 
          For now, we will add a hint.
        */}
        <i className="hint">Click to view full code</i>
      </div>

      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}

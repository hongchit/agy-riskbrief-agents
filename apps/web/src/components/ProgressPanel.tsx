import React from "react";

interface ProgressPanelProps {
  stage: string;
  pct: number;
  status: string;
}

export const ProgressPanel: React.FC<ProgressPanelProps> = ({ stage, pct, status }) => {
  const getStageIcon = () => {
    if (status === "failed") return "❌";
    if (pct >= 100) return "✅";
    return "⚙️";
  };

  return (
    <div className="card mb-md" style={{ borderLeft: "4px solid var(--primary)" }}>
      <div className="flex-space mb-sm">
        <h4 style={{ fontWeight: 700, fontSize: "1.05rem" }}>
          {getStageIcon()} Workflow Stage: {stage}
        </h4>
        <span style={{ fontSize: "0.85rem", color: "var(--text-secondary)" }}>
          {pct}%
        </span>
      </div>

      <div className="progress-container">
        <div
          className="progress-bar"
          style={{
            width: `${pct}%`,
            background: status === "failed" ? "var(--danger)" : "var(--primary-grad)",
          }}
        />
      </div>

      <p style={{ fontSize: "0.85rem", color: "var(--text-muted)", marginTop: "0.5rem" }}>
        {status === "failed"
          ? "Execution failed. Please check inputs, ticker availability, or log traces."
          : pct >= 100
          ? "Analysis completed! Review findings below."
          : "Orchestrating agent steps... Retrieving and evaluating disclosures."}
      </p>
    </div>
  );
};

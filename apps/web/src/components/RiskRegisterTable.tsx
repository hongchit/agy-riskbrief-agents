import React from "react";
import { RiskRegisterRow } from "../types/riskbrief";

interface TableProps {
  risks: RiskRegisterRow[];
}

export const RiskRegisterTable: React.FC<TableProps> = ({ risks }) => {
  const getRatingClass = (rating: string) => {
    const r = rating.toLowerCase();
    if (r.includes("high")) return "badge-high";
    if (r.includes("research") || r.includes("priority")) return "badge-priority";
    if (r.includes("monitor")) return "badge-monitor";
    return "badge-background";
  };

  if (risks.length === 0) {
    return (
      <div className="card mb-md" style={{ padding: "3rem", textAlign: "center", color: "var(--text-muted)" }}>
        <p>No risk items extracted. Submit a request to generate a register.</p>
      </div>
    );
  }

  return (
    <div className="card mb-md">
      <h3 className="card-title">
        <span>📋</span> Risk Register Table
      </h3>
      <div className="table-container">
        <table className="table-custom">
          <thead>
            <tr>
              <th>#</th>
              <th>Theme</th>
              <th>Category</th>
              <th>Summary</th>
              <th style={{ textAlign: "center" }}>Score</th>
              <th>Rating</th>
              <th>Evidence</th>
              <th>Follow-up Action</th>
            </tr>
          </thead>
          <tbody>
            {risks.map((row, idx) => (
              <tr key={idx}>
                <td style={{ fontWeight: 700 }}>{idx + 1}</td>
                <td style={{ fontWeight: 600, minWidth: "120px" }}>
                  {row.risk_theme}
                  {row.comparison_status && (
                    <div className="badge badge-comparison">
                      Δ {row.comparison_status}
                    </div>
                  )}
                </td>
                <td style={{ color: "var(--text-secondary)", minWidth: "130px" }}>
                  {row.category}
                </td>
                <td style={{ fontSize: "0.85rem", maxWidth: "250px", wordBreak: "break-word" }}>
                  {row.summary}
                </td>
                <td style={{ textAlign: "center", fontWeight: 700, minWidth: "60px" }}>
                  {row.total_score}/20
                  <div style={{ fontSize: "0.7rem", color: "var(--text-muted)", fontWeight: "normal" }}>
                    (M:{row.materiality} S:{row.specificity} E:{row.evidence_strength} T:{row.time_horizon})
                  </div>
                </td>
                <td>
                  <span className={`badge ${getRatingClass(row.rating)}`}>
                    {row.rating}
                  </span>
                </td>
                <td style={{ fontSize: "0.8rem", color: "var(--text-muted)", fontStyle: "italic" }}>
                  {row.evidence}
                </td>
                <td style={{ fontSize: "0.85rem", color: "var(--text-secondary)", maxWidth: "200px" }}>
                  {row.follow_up}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

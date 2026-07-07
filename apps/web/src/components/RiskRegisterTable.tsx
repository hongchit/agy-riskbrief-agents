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
              <th style={{ width: "50px" }}>#</th>
              <th>Theme</th>
              <th>Category</th>
              <th style={{ textAlign: "center", width: "120px" }}>Score</th>
              <th style={{ width: "160px" }}>Rating</th>
            </tr>
          </thead>
          <tbody>
            {risks.map((row, idx) => (
              <React.Fragment key={idx}>
                {/* Row 1: Primary metadata */}
                <tr style={{ background: "rgba(255, 255, 255, 0.02)" }}>
                  <td
                    rowSpan={4}
                    style={{
                      fontWeight: 700,
                      verticalAlign: "middle",
                      textAlign: "center",
                      borderRight: "1px solid var(--border-color)",
                      background: "rgba(255, 255, 255, 0.01)"
                    }}
                  >
                    {idx + 1}
                  </td>
                  <td style={{ fontWeight: 600, minWidth: "150px" }}>
                    {row.risk_theme}
                    {row.comparison_status && (
                      <span className="badge badge-comparison" style={{ marginLeft: "0.5rem" }}>
                        Δ {row.comparison_status}
                      </span>
                    )}
                  </td>
                  <td style={{ color: "var(--text-secondary)", minWidth: "130px" }}>
                    {row.category}
                  </td>
                  <td style={{ textAlign: "center", fontWeight: 700, minWidth: "100px" }}>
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
                </tr>

                {/* Row 2: Summary */}
                <tr>
                  <td colSpan={4} style={{ fontSize: "0.88rem", lineHeight: "1.5", padding: "0.6rem 1rem" }}>
                    <strong style={{ color: "var(--secondary)", marginRight: "0.5rem" }}>Summary:</strong>
                    {row.summary}
                  </td>
                </tr>

                {/* Row 3: Evidence */}
                <tr>
                  <td colSpan={4} style={{ fontSize: "0.85rem", color: "var(--text-muted)", fontStyle: "italic", padding: "0.6rem 1rem" }}>
                    <strong style={{ color: "var(--secondary)", fontStyle: "normal", marginRight: "0.5rem" }}>Evidence:</strong>
                    {row.evidence}
                  </td>
                </tr>

                {/* Row 4: Follow-up Action */}
                <tr style={{ borderBottom: "2px solid var(--border-color)" }}>
                  <td colSpan={4} style={{ fontSize: "0.85rem", color: "var(--text-secondary)", padding: "0.6rem 1rem" }}>
                    <strong style={{ color: "var(--secondary)", marginRight: "0.5rem" }}>Follow-up Action:</strong>
                    {row.follow_up}
                  </td>
                </tr>
              </React.Fragment>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

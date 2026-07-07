import React from "react";

export const ScoreExplanation: React.FC = () => {
  return (
    <div className="card mb-md">
      <h3 className="card-title">
        <span>📖</span> Rubric & Scoring Rubric Explanation
      </h3>
      <div style={{ fontSize: "0.875rem", color: "var(--text-secondary)" }}>
        <p style={{ marginBottom: "1rem" }}>
          Risks are scored using <strong>Disclosure Risk Score v1</strong>:
        </p>
        <div style={{ background: "rgba(255,255,255,0.03)", padding: "1rem", borderRadius: "8px", border: "1px solid var(--border-muted)", marginBottom: "1rem" }}>
          <p style={{ fontFamily: "monospace", fontSize: "0.95rem", color: "var(--primary)", textAlign: "center", fontWeight: "bold" }}>
            Total Score = Materiality + Specificity + Evidence Strength + Time Horizon Relevance
          </p>
        </div>

        <div style={{ display: "grid", gridTemplateColumns: "1fr", gap: "1rem" }}>
          <div>
            <h5 style={{ color: "var(--text-primary)", fontWeight: 600 }}>Materiality (1–5)</h5>
            <p style={{ fontSize: "0.8rem", color: "var(--text-muted)", marginBottom: "0.25rem" }}>
              How significantly this risk could impact the investment thesis, liquidity, valuation, or business model.
            </p>
            <span style={{ fontSize: "0.75rem", background: "rgba(59,130,246,0.1)", color: "var(--primary)", padding: "0.1rem 0.4rem", borderRadius: "4px" }}>
              1 = Background | 3 = Operational Impact | 5 = Thesis-Breaking Materiality
            </span>
          </div>

          <div>
            <h5 style={{ color: "var(--text-primary)", fontWeight: 600 }}>Specificity (1–5)</h5>
            <p style={{ fontSize: "0.8rem", color: "var(--text-muted)", marginBottom: "0.25rem" }}>
              Whether the risk statement details specific company dynamics, numbers, or is generic boilerplate.
            </p>
            <span style={{ fontSize: "0.75rem", background: "rgba(16,185,129,0.1)", color: "var(--secondary)", padding: "0.1rem 0.4rem", borderRadius: "4px" }}>
              1 = Generic Boilerplate | 3 = Some Company Detail | 5 = Quantified/Highly Specific
            </span>
          </div>

          <div>
            <h5 style={{ color: "var(--text-primary)", fontWeight: 600 }}>Evidence Strength (1–5)</h5>
            <p style={{ fontSize: "0.8rem", color: "var(--text-muted)", marginBottom: "0.25rem" }}>
              The level of repeated, explicit support for this disclosure theme within the filing document text.
            </p>
            <span style={{ fontSize: "0.75rem", background: "rgba(245,158,11,0.1)", color: "var(--warning)", padding: "0.1rem 0.4rem", borderRadius: "4px" }}>
              1 = Weak Inference | 3 = Supported | 5 = Direct, Repeated Support
            </span>
          </div>

          <div>
            <h5 style={{ color: "var(--text-primary)", fontWeight: 600 }}>Time Horizon Relevance (1–5)</h5>
            <p style={{ fontSize: "0.8rem", color: "var(--text-muted)", marginBottom: "0.25rem" }}>
              The urgency and timeline of relevance for analysts.
            </p>
            <span style={{ fontSize: "0.75rem", background: "rgba(239,68,68,0.1)", color: "var(--danger)", padding: "0.1rem 0.4rem", borderRadius: "4px" }}>
              1 = Long-term Only | 3 = Annual/Quarterly | 5 = Near-term, Active Event
            </span>
          </div>
        </div>

        <div style={{ marginTop: "1.25rem", borderTop: "1px solid var(--border-muted)", paddingTop: "1rem" }}>
          <p style={{ fontWeight: 600, color: "var(--text-primary)", marginBottom: "0.5rem" }}>Rating Translation:</p>
          <ul style={{ listStyleType: "none", display: "flex", gap: "0.75rem", flexWrap: "wrap", fontSize: "0.8rem" }}>
            <li><span className="badge badge-background">4–8</span> Background</li>
            <li><span className="badge badge-monitor">9–12</span> Monitor</li>
            <li><span className="badge badge-priority">13–16</span> Research Priority</li>
            <li><span className="badge badge-high">17–20</span> High-Priority Risk</li>
          </ul>
        </div>
      </div>
    </div>
  );
};

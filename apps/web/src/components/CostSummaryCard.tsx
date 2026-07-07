import React from "react";
import { CostSummary } from "../types/riskbrief";

interface CostSummaryProps {
  cost: CostSummary;
}

export const CostSummaryCard: React.FC<CostSummaryProps> = ({ cost }) => {
  return (
    <div className="card mb-md">
      <h3 className="card-title">
        <span>📊</span> Token & Cost Telemetry
      </h3>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1.25rem" }}>
        <div>
          <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)", display: "block", marginBottom: "0.5rem" }}>
            Token Usage
          </span>
          <div style={{ display: "flex", flexDirection: "column", gap: "0.25rem", fontSize: "0.85rem" }}>
            <div className="flex-space">
              <span style={{ color: "var(--text-muted)" }}>Filing Text:</span>
              <span style={{ fontWeight: 600 }}>{cost.filing_text_tokens.toLocaleString()}</span>
            </div>
            <div className="flex-space">
              <span style={{ color: "var(--text-muted)" }}>Prompt/Input:</span>
              <span style={{ fontWeight: 600 }}>{cost.input_tokens.toLocaleString()}</span>
            </div>
            <div className="flex-space">
              <span style={{ color: "var(--text-muted)" }}>Generated/Output:</span>
              <span style={{ fontWeight: 600 }}>{cost.output_tokens.toLocaleString()}</span>
            </div>
          </div>
        </div>

        <div>
          <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)", display: "block", marginBottom: "0.5rem" }}>
            Estimated LLM Cost
          </span>
          <div style={{ display: "flex", flexDirection: "column", gap: "0.25rem", fontSize: "0.85rem" }}>
            <div className="flex-space">
              <span style={{ color: "var(--text-muted)" }}>Input Cost:</span>
              <span>${cost.input_cost.toFixed(6)}</span>
            </div>
            <div className="flex-space">
              <span style={{ color: "var(--text-muted)" }}>Output Cost:</span>
              <span>${cost.output_cost.toFixed(6)}</span>
            </div>
            <div className="flex-space" style={{ borderTop: "1px dashed var(--border-muted)", paddingTop: "0.25rem", marginTop: "0.25rem" }}>
              <span style={{ color: "var(--text-primary)", fontWeight: 600 }}>Total Cost:</span>
              <span style={{ color: "var(--secondary)", fontWeight: 700 }}>
                ${cost.total_cost.toFixed(6)}
              </span>
            </div>
          </div>
        </div>
      </div>

      <div style={{ borderTop: "1px solid var(--border-muted)", paddingTop: "0.75rem", marginTop: "1rem", display: "flex", justifyContent: "space-between", alignItems: "center", fontSize: "0.8rem", color: "var(--text-muted)" }}>
        <span>Model Utilized:</span>
        <span style={{ fontWeight: 600, color: "var(--text-secondary)" }}>{cost.model_used}</span>
      </div>
    </div>
  );
};

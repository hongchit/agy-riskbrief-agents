import React from "react";
import { FilingReviewed } from "../types/riskbrief";

interface MetadataProps {
  ticker: string;
  companyName: string;
  filings: FilingReviewed[];
}

export const FilingMetadataCard: React.FC<MetadataProps> = ({
  ticker,
  companyName,
  filings,
}) => {
  return (
    <div className="card mb-md">
      <h3 className="card-title">
        <span>🏢</span> Filing & Company Information
      </h3>
      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem", marginBottom: "1rem" }}>
        <div>
          <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>Company Name</span>
          <p style={{ fontWeight: 700, fontSize: "1.1rem" }}>{companyName}</p>
        </div>
        <div>
          <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)" }}>Ticker Symbol</span>
          <p style={{ fontWeight: 700, fontSize: "1.1rem" }}>{ticker}</p>
        </div>
      </div>

      <div style={{ borderTop: "1px solid var(--border-muted)", paddingTop: "0.75rem" }}>
        <span style={{ fontSize: "0.8rem", color: "var(--text-secondary)", display: "block", marginBottom: "0.5rem" }}>
          Filings Reviewed
        </span>
        {filings.length === 0 ? (
          <p style={{ fontSize: "0.9rem", color: "var(--text-muted)" }}>No filings loaded.</p>
        ) : (
          <ul style={{ listStyleType: "none", fontSize: "0.85rem" }}>
            {filings.map((f, idx) => (
              <li
                key={idx}
                style={{
                  display: "flex",
                  justifyContent: "space-between",
                  padding: "0.35rem 0",
                  borderBottom: idx < filings.length - 1 ? "1px dashed var(--border-muted)" : "none",
                }}
              >
                <span style={{ fontWeight: 600 }}>{f.form_type} report</span>
                <span style={{ color: "var(--text-secondary)" }}>Filed: {f.filing_date}</span>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
};

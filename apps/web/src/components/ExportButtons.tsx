import React from "react";
import { getDownloadUrl } from "../services/apiClient";

interface ExportProps {
  markdownUrl: string;
  csvUrl: string;
}

export const ExportButtons: React.FC<ExportProps> = ({ markdownUrl, csvUrl }) => {
  const handleDownload = (relativeUrl: string) => {
    if (!relativeUrl) return;
    const url = getDownloadUrl(relativeUrl);
    window.open(url, "_blank");
  };

  return (
    <div className="card mb-md">
      <h3 className="card-title">
        <span>💾</span> Export Risk Register
      </h3>
      <p style={{ fontSize: "0.85rem", color: "var(--text-secondary)", marginBottom: "1.25rem" }}>
        Save and download this risk register for your audit trail or investment reports.
      </p>

      <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: "1rem" }}>
        <button
          className="btn btn-secondary"
          onClick={() => handleDownload(markdownUrl)}
          disabled={!markdownUrl}
          style={{ cursor: markdownUrl ? "pointer" : "not-allowed" }}
        >
          <span>📄</span> Export Markdown
        </button>
        <button
          className="btn btn-secondary"
          onClick={() => handleDownload(csvUrl)}
          disabled={!csvUrl}
          style={{ cursor: csvUrl ? "pointer" : "not-allowed" }}
        >
          <span>📊</span> Export CSV
        </button>
      </div>
    </div>
  );
};

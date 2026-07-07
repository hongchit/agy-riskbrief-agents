import React from "react";

interface RequestFormProps {
  ticker: string;
  setTicker: (val: string) => void;
  categories: string[];
  setCategories: (val: string[]) => void;
  includeItem7: boolean;
  setIncludeItem7: (val: boolean) => void;
  includeItem7a: boolean;
  setIncludeItem7a: (val: boolean) => void;
  include10q: boolean;
  setInclude10q: (val: boolean) => void;
  include8k: boolean;
  setInclude8k: (val: boolean) => void;
  comparePrevious: boolean;
  setComparePrevious: (val: boolean) => void;
  analystGuidance: string;
  setAnalystGuidance: (val: string) => void;
  onSubmit: (e: React.FormEvent) => void;
  loading: boolean;
  disabled: boolean;
}

const CATEGORY_OPTIONS = [
  "All",
  "Business / demand risk",
  "Competitive risk",
  "Supply chain risk",
  "Regulatory / legal risk",
  "Technology / cybersecurity risk",
  "Financial / liquidity risk",
  "Market risk",
  "Operational risk",
  "Customer / supplier concentration risk",
  "Macroeconomic / geopolitical risk",
  "Governance / management risk",
  "Event-driven risk",
];

export const RiskBriefRequestForm: React.FC<RequestFormProps> = ({
  ticker,
  setTicker,
  categories,
  setCategories,
  includeItem7,
  setIncludeItem7,
  includeItem7a,
  setIncludeItem7a,
  include10q,
  setInclude10q,
  include8k,
  setInclude8k,
  comparePrevious,
  setComparePrevious,
  analystGuidance,
  setAnalystGuidance,
  onSubmit,
  loading,
  disabled,
}) => {
  const toggleCategory = (cat: string) => {
    if (cat === "All") {
      setCategories(["All"]);
      return;
    }

    let next = categories.filter((c) => c !== "All");
    if (next.includes(cat)) {
      next = next.filter((c) => c !== cat);
      if (next.length === 0) {
        next = ["All"];
      }
    } else {
      next.push(cat);
    }
    setCategories(next);
  };

  return (
    <form onSubmit={onSubmit} className="card">
      <h3 className="card-title">
        <span>⚡</span> RiskBrief Request
      </h3>

      <div className="form-group">
        <label className="form-label">Company Ticker (US Stocks/ETFs)</label>
        <input
          type="text"
          className="form-input"
          placeholder="e.g. NVDA, AAPL, TSLA"
          value={ticker}
          onChange={(e) => setTicker(e.target.value)}
          required
        />
      </div>

      <div className="form-group">
        <div style={{ display: "flex", justifyContent: "space-between" }}>
          <label className="form-label">Analyst Custom Guidance (Optional)</label>
          <span style={{ fontSize: "0.75rem", color: analystGuidance.length >= 100 ? "var(--danger)" : "var(--text-muted)" }}>
            {analystGuidance.length}/100
          </span>
        </div>
        <input
          type="text"
          className="form-input"
          placeholder="e.g. Focus on AI competition or supply shortfalls"
          value={analystGuidance}
          onChange={(e) => setAnalystGuidance(e.target.value.slice(0, 100))}
          maxLength={100}
        />
      </div>

      <div className="form-group">
        <label className="form-label">Risk Categories to Filter</label>
        <div className="pill-grid">
          {CATEGORY_OPTIONS.map((cat) => {
            const isActive = categories.includes(cat);
            return (
              <div
                key={cat}
                className={`pill ${isActive ? "pill-active" : ""}`}
                onClick={() => toggleCategory(cat)}
              >
                {cat}
              </div>
            );
          })}
        </div>
      </div>

      <div className="form-group">
        <label className="form-label">Filing Options</label>
        <div className="checkbox-group">
          <label className="checkbox-label">
            <input
              type="checkbox"
              className="checkbox-input"
              checked={includeItem7}
              onChange={(e) => setIncludeItem7(e.target.checked)}
            />
            Include 10-K Item 7 (MD&A / Liquidity)
          </label>
          <label className="checkbox-label">
            <input
              type="checkbox"
              className="checkbox-input"
              checked={includeItem7a}
              onChange={(e) => setIncludeItem7a(e.target.checked)}
            />
            Include 10-K Item 7A (Market / FX Risk)
          </label>
          <label className="checkbox-label">
            <input
              type="checkbox"
              className="checkbox-input"
              checked={include10q}
              onChange={(e) => setInclude10q(e.target.checked)}
            />
            Include latest 10-Q Item 1A (Recent Updates)
          </label>
          <label className="checkbox-label">
            <input
              type="checkbox"
              className="checkbox-input"
              checked={include8k}
              onChange={(e) => setInclude8k(e.target.checked)}
            />
            Include latest 8-K event summary
          </label>
          <label className="checkbox-label">
            <input
              type="checkbox"
              className="checkbox-input"
              checked={comparePrevious}
              onChange={(e) => setComparePrevious(e.target.checked)}
            />
            Compare with previous annual report (10-K)
          </label>
        </div>
      </div>

      <button
        type="submit"
        className="btn btn-primary mt-md"
        disabled={loading || disabled || !ticker.trim()}
      >
        {loading ? "Processing Workflow..." : "Generate Risk Register"}
      </button>
    </form>
  );
};

"use client";

import React, { useState, useEffect } from "react";
import { EdgarContactForm } from "../components/EdgarContactForm";
import { RiskBriefRequestForm } from "../components/RiskBriefRequestForm";
import { ProgressPanel } from "../components/ProgressPanel";
import { FilingMetadataCard } from "../components/FilingMetadataCard";
import { RiskRegisterTable } from "../components/RiskRegisterTable";
import { ScoreExplanation } from "../components/ScoreExplanation";
import { CostSummaryCard } from "../components/CostSummaryCard";
import { ExportButtons } from "../components/ExportButtons";

import { startRiskBriefWorkflow, getWorkflowStatus } from "../services/apiClient";
import { RiskBriefResponse, TaskProgress } from "../types/riskbrief";

export default function Home() {
  // Edgar Tracking States
  const [email, setEmail] = useState("");
  const [organization, setOrganization] = useState("");
  const [defaultEmail, setDefaultEmail] = useState("analyst@riskbrief.com");
  const [defaultOrg, setDefaultOrg] = useState("");
  const [emailError, setEmailError] = useState<string | null>(null);

  // Health and verification states
  const [systemStatus, setSystemStatus] = useState<"checking" | "healthy" | "degraded" | "disconnected">("checking");
  const [systemErrors, setSystemErrors] = useState<string[]>([]);

  // Periodic health checks on mount
  useEffect(() => {
    const checkHealth = async () => {
      const controller = new AbortController();
      const timeoutId = setTimeout(() => controller.abort(), 4000); // 4 seconds timeout

      try {
        const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
        const res = await fetch(`${API_BASE_URL}/api/health`, { signal: controller.signal });
        clearTimeout(timeoutId);
        if (res.ok) {
          const data = await res.json();
          if (data.status === "healthy") {
            setSystemStatus("healthy");
            setSystemErrors([]);
          } else {
            setSystemStatus("degraded");
            setSystemErrors(data.errors || ["Degraded configuration status"]);
          }
        } else {
          setSystemStatus("disconnected");
        }
      } catch (err) {
        clearTimeout(timeoutId);
        setSystemStatus("disconnected");
      }
    };

    checkHealth();
    const interval = setInterval(checkHealth, 10000); // Check every 10 seconds
    return () => clearInterval(interval);
  }, []);

  // Load defaults from backend config on mount
  useEffect(() => {
    const loadConfig = async () => {
      try {
        const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
        const res = await fetch(`${API_BASE_URL}/api/config`);
        if (res.ok) {
          const data = await res.json();
          if (data.default_email) {
            setEmail(data.default_email);
            setDefaultEmail(data.default_email);
          }
          if (data.default_org !== undefined) {
            setOrganization(data.default_org);
            setDefaultOrg(data.default_org);
          }
        }
      } catch (err) {
        console.error("Failed to load config from backend", err);
      }
    };
    loadConfig();
  }, []);

  // Request Form States
  const [ticker, setTicker] = useState("NVDA");
  const [categories, setCategories] = useState<string[]>(["All"]);
  const [includeItem7, setIncludeItem7] = useState(false);
  const [includeItem7a, setIncludeItem7a] = useState(false);
  const [include10q, setInclude10q] = useState(false);
  const [include8k, setInclude8k] = useState(false);
  const [comparePrevious, setComparePrevious] = useState(false);
  const [analystGuidance, setAnalystGuidance] = useState("");

  // Task Status Tracking
  const [taskId, setTaskId] = useState<string | null>(null);
  const [progress, setProgress] = useState<TaskProgress | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Poll status when taskId is active
  useEffect(() => {
    if (!taskId) return;

    let timer: NodeJS.Timeout;

    const checkStatus = async () => {
      try {
        const data = await getWorkflowStatus(taskId);
        setProgress(data);

        if (data.status === "completed") {
          setLoading(false);
          setTaskId(null);
        } else if (data.status === "failed") {
          setLoading(false);
          setTaskId(null);
          setError(data.result?.executive_summary || "Workflow failed during orchestration.");
        } else {
          // Poll again in 1.5 seconds
          timer = setTimeout(checkStatus, 1500);
        }
      } catch (err: any) {
        setLoading(false);
        setTaskId(null);
        setError(`Failed to fetch status: ${err.message}`);
      }
    };

    checkStatus();

    return () => clearTimeout(timer);
  }, [taskId]);

  const validateEmail = (emailVal: string) => {
    if (!emailVal) {
      setEmailError("A valid email is required for SEC EDGAR access.");
      return false;
    }
    const re = /^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$/;
    if (!re.test(emailVal)) {
      setEmailError("Please enter a valid email address.");
      return false;
    }
    setEmailError(null);
    return true;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setProgress(null);

    if (!validateEmail(email)) {
      return;
    }

    setLoading(true);

    try {
      const response = await startRiskBriefWorkflow({
        email,
        organization: organization || undefined,
        ticker,
        request_type: "create_risk_register",
        categories,
        include_item_7: includeItem7,
        include_item_7a: includeItem7a,
        include_latest_10q: include10q,
        include_latest_8k: include8k,
        compare_previous_10k: comparePrevious,
        analyst_guidance: analystGuidance || undefined,
      });

      setTaskId(response.task_id);
    } catch (err: any) {
      setLoading(false);
      setError(err.message || "Failed to start workflow.");
    }
  };

  // Helper to click pre-fill prompts
  const applyExample = (action: string) => {
    setAnalystGuidance("");
    if (action === "regulatory") {
      setTicker("TSLA");
      setCategories(["Regulatory / legal risk"]);
      setIncludeItem7(false);
      setIncludeItem7a(false);
      setInclude10q(false);
      setInclude8k(false);
      setComparePrevious(false);
    } else if (action === "10q") {
      setTicker("AAPL");
      setCategories(["All"]);
      setInclude10q(true);
      setInclude8k(false);
      setComparePrevious(false);
    } else if (action === "compare") {
      setTicker("NVDA");
      setCategories(["All"]);
      setComparePrevious(true);
      setInclude10q(false);
      setInclude8k(false);
    }
  };

  const results = progress?.result;

  return (
    <div className="app-container">
      <header className="header" style={{ position: "relative" }}>
        <div style={{ position: "absolute", top: 0, right: 0 }}>
          {systemStatus === "healthy" && (
            <span style={{ fontSize: "0.85rem", background: "rgba(16, 185, 129, 0.1)", color: "var(--secondary)", padding: "0.35rem 0.75rem", borderRadius: "9999px", border: "1px solid rgba(16, 185, 129, 0.2)", display: "inline-flex", alignItems: "center", gap: "0.35rem" }}>
              <span style={{ width: "8px", height: "8px", background: "var(--secondary)", borderRadius: "50%", display: "inline-block" }}></span>
              Backend: Connected 🟢
            </span>
          )}
          {systemStatus === "degraded" && (
            <span style={{ fontSize: "0.85rem", background: "rgba(245, 158, 11, 0.1)", color: "var(--warning)", padding: "0.35rem 0.75rem", borderRadius: "9999px", border: "1px solid rgba(245, 158, 11, 0.2)", display: "inline-flex", alignItems: "center", gap: "0.35rem" }} title={systemErrors.join(", ")}>
              <span style={{ width: "8px", height: "8px", background: "var(--warning)", borderRadius: "50%", display: "inline-block" }}></span>
              Backend: Degraded 🟡
            </span>
          )}
          {systemStatus === "disconnected" && (
            <span style={{ fontSize: "0.85rem", background: "rgba(239, 68, 68, 0.1)", color: "var(--danger)", padding: "0.35rem 0.75rem", borderRadius: "9999px", border: "1px solid rgba(239, 68, 68, 0.2)", display: "inline-flex", alignItems: "center", gap: "0.35rem" }}>
              <span style={{ width: "8px", height: "8px", background: "var(--danger)", borderRadius: "50%", display: "inline-block" }}></span>
              Backend: Offline 🔴
            </span>
          )}
          {systemStatus === "checking" && (
            <span style={{ fontSize: "0.85rem", color: "var(--text-muted)", display: "inline-flex", alignItems: "center", gap: "0.35rem" }}>
              Backend: Checking...
            </span>
          )}
        </div>
        <h1>RiskBrief Agent MVP</h1>
        <p>Convert public SEC disclosures into evidence-grounded risk registers</p>
      </header>

      <div className="grid-dashboard">
        {/* Left Control Column */}
        <div>
          <EdgarContactForm
            email={email}
            setEmail={setEmail}
            organization={organization}
            setOrganization={setOrganization}
            validationError={emailError}
            placeholderEmail={defaultEmail}
            placeholderOrg={defaultOrg}
          />

          <RiskBriefRequestForm
            ticker={ticker}
            setTicker={setTicker}
            categories={categories}
            setCategories={setCategories}
            includeItem7={includeItem7}
            setIncludeItem7={setIncludeItem7}
            includeItem7a={includeItem7a}
            setIncludeItem7a={setIncludeItem7a}
            include10q={include10q}
            setInclude10q={setInclude10q}
            include8k={include8k}
            setInclude8k={setInclude8k}
            comparePrevious={comparePrevious}
            setComparePrevious={setComparePrevious}
            analystGuidance={analystGuidance}
            setAnalystGuidance={setAnalystGuidance}
            onSubmit={handleSubmit}
            loading={loading}
            disabled={!email || !!emailError}
          />

          {/* Quick Examples */}
          <div className="card mt-md">
            <h4 style={{ fontWeight: 700, fontSize: "0.95rem", marginBottom: "0.75rem" }}>
              💡 Example Scenarios
            </h4>
            <div style={{ display: "flex", flexDirection: "column", gap: "0.5rem" }}>
              <button
                className="btn btn-secondary"
                style={{ fontSize: "0.8rem", padding: "0.5rem 1rem", justifyContent: "flex-start" }}
                onClick={() => applyExample("regulatory")}
              >
                🔍 TSLA: Show only regulatory risks
              </button>
              <button
                className="btn btn-secondary"
                style={{ fontSize: "0.8rem", padding: "0.5rem 1rem", justifyContent: "flex-start" }}
                onClick={() => applyExample("10q")}
              >
                🔍 AAPL: Include latest 10-Q risk update
              </button>
              <button
                className="btn btn-secondary"
                style={{ fontSize: "0.8rem", padding: "0.5rem 1rem", justifyContent: "flex-start" }}
                onClick={() => applyExample("compare")}
              >
                🔍 NVDA: Compare consecutive annual 10-Ks
              </button>
            </div>
          </div>
        </div>

        {/* Right Output Column */}
        <div>
          {/* Error Banner */}
          {error && (
            <div
              className="card mb-md"
              style={{ borderLeft: "4px solid var(--danger)", background: "rgba(239, 68, 68, 0.1)" }}
            >
              <h4 className="text-danger" style={{ fontWeight: 700, marginBottom: "0.5rem" }}>
                Error Running Workflow
              </h4>
              <p style={{ fontSize: "0.9rem" }}>{error}</p>
            </div>
          )}

          {/* Progress / Status display */}
          {progress && (progress.status === "running" || progress.status === "failed") && (
            <ProgressPanel
              stage={progress.stage}
              pct={progress.progress_pct}
              status={progress.status}
            />
          )}

          {/* Result view */}
          {results && results.status === "completed" && (
            <>
              {/* Filing metadata card */}
              <FilingMetadataCard
                ticker={results.company.ticker}
                companyName={results.company.company_name}
                filings={results.filings_reviewed}
              />

              {/* Executive Summary */}
              <div className="card mb-md">
                <h3 className="card-title">
                  <span>📝</span> Executive Summary
                </h3>
                <p style={{ fontSize: "0.95rem", lineHeight: "1.6", color: "var(--text-primary)" }}>
                  {results.executive_summary}
                </p>
                {results.preprocessing.applied && (
                  <div
                    style={{
                      marginTop: "1rem",
                      padding: "0.75rem",
                      background: "rgba(59, 130, 246, 0.08)",
                      border: "1px dashed var(--border-glow)",
                      borderRadius: "8px",
                      fontSize: "0.825rem",
                      color: "var(--text-secondary)",
                    }}
                  >
                    ℹ️ <strong>NLP Preprocessing Note:</strong> {results.preprocessing.message}
                  </div>
                )}
              </div>

              {/* Risk Register Table */}
              <RiskRegisterTable risks={results.risk_register} />

              {/* Scoring translation */}
              <ScoreExplanation />

              {/* Cost Summary Card */}
              <CostSummaryCard cost={results.cost_summary} />

              {/* Export buttons */}
              <ExportButtons
                markdownUrl={results.artifacts.markdown_url}
                csvUrl={results.artifacts.csv_url}
              />

              {/* Safety Caveat Card */}
              <div
                className="card mb-md"
                style={{
                  background: "rgba(245, 158, 11, 0.05)",
                  borderLeft: "4px solid var(--warning)",
                }}
              >
                <h4 className="text-warning" style={{ fontWeight: 700, fontSize: "0.95rem", marginBottom: "0.5rem" }}>
                  ⚠️ Professional Research Caveat
                </h4>
                <p style={{ fontSize: "0.825rem", color: "var(--text-secondary)", fontStyle: "italic", lineHeight: "1.5" }}>
                  {results.caveat}
                </p>
              </div>
            </>
          )}

          {/* Empty initial state */}
          {!progress && !error && (
            <div
              className="card"
              style={{
                padding: "5rem 2rem",
                textAlign: "center",
                background: "rgba(255,255,255,0.01)",
                borderStyle: "dashed",
              }}
            >
              <h3 style={{ fontWeight: 700, fontSize: "1.5rem", marginBottom: "0.75rem" }}>
                Awaiting Analysis
              </h3>
              <p style={{ color: "var(--text-secondary)", maxWidth: "450px", margin: "0 auto", fontSize: "0.95rem" }}>
                Provide your SEC EDGAR identity email, select a ticker symbol, choose your filing items, and click
                "Generate Risk Register" to run the agentic workflow.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}

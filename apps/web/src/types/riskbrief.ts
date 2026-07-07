export interface RiskRegisterRow {
  risk_theme: string;
  category: string;
  summary: string;
  materiality: number;
  specificity: number;
  evidence_strength: number;
  time_horizon: number;
  total_score: number;
  rating: string;
  evidence: string;
  follow_up: string;
  comparison_status?: string | null;
}

export interface FilingReviewed {
  form_type: string;
  filing_date: string;
  accession_number: string;
}

export interface CostSummary {
  filing_text_tokens: number;
  input_tokens: number;
  output_tokens: number;
  input_cost: number;
  output_cost: number;
  total_cost: number;
  model_used: string;
}

export interface RiskBriefResponse {
  status: string;
  company: {
    ticker: string;
    company_name: string;
  };
  filings_reviewed: FilingReviewed[];
  preprocessing: {
    applied: boolean;
    message: string | null;
  };
  executive_summary: string;
  risk_register: RiskRegisterRow[];
  sections_reviewed: string[];
  caveat: string;
  cost_summary: CostSummary;
  artifacts: {
    markdown_url: string;
    csv_url: string;
  };
}

export interface TaskProgress {
  task_id: string;
  stage: string;
  progress_pct: number;
  status: "running" | "completed" | "failed";
  result?: RiskBriefResponse;
}

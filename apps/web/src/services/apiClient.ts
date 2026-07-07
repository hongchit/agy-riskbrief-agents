import { RiskBriefResponse, TaskProgress } from "../types/riskbrief";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export async function startRiskBriefWorkflow(payload: {
  email: string;
  organization?: string;
  ticker: string;
  request_type: string;
  categories: string[];
  include_item_7: boolean;
  include_item_7a: boolean;
  include_latest_10q: boolean;
  include_latest_8k: boolean;
  compare_previous_10k: boolean;
  analyst_guidance?: string;
}): Promise<{ task_id: string; status: string }> {
  const response = await fetch(`${API_BASE_URL}/api/riskbrief`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`Failed to start workflow: ${errorText || response.statusText}`);
  }

  return response.json();
}

export async function getWorkflowStatus(taskId: string): Promise<TaskProgress> {
  const response = await fetch(`${API_BASE_URL}/api/riskbrief/status/${taskId}`);

  if (!response.ok) {
    const errorText = await response.text();
    throw new Error(`Failed to fetch status: ${errorText || response.statusText}`);
  }

  return response.json();
}

export function getDownloadUrl(relativeUrl: string): string {
  if (relativeUrl.startsWith("http")) {
    return relativeUrl;
  }
  return `${API_BASE_URL}${relativeUrl}`;
}

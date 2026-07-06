const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export type UserRole = "judge" | "lawyer" | "admin";

export interface CaseRecord {
  case_id: string;
  title: string;
  year: number;
  jurisdiction: string;
  crime_type: string;
  ipc_sections: string[];
  summary: string;
  full_judgment?: string;
  evidence?: string;
  verdict: string;
  sentence?: string;
  similarity_score?: number;
  parties?: Record<string, string> | null;
  match_reason?: string;
}

export interface DashboardData {
  overview: {
    total_cases: number;
    pending: number;
    convicted: number;
    acquitted: number;
    avg_resolution_days: number;
  };
  recent_activity: Array<{ case_id: string; title: string; action: string; timestamp: string }>;
  ai_summary: string;
}

export interface AnalyticsData {
  overview: Record<string, number>;
  trends: Array<{ year: number; count: number }>;
  crime_distribution: Array<{ crime_type: string; count: number }>;
  ipc_frequency: Array<{ ipc_section: string; count: number }>;
  verdict_distribution: Array<{ verdict: string; count: number }>;
  jurisdiction_stats: Array<{ jurisdiction: string; count: number }>;
  backlog_heatmap: Array<{ year: number; jurisdiction: string; count: number }>;
}

export interface PdfAnalysis {
  case_summary: string;
  crime_classification: string;
  severity: string;
  named_entities: Record<string, string[]>;
  ipc_sections: Array<{
    section: string;
    title: string;
    confidence: number;
    reasoning: string;
    evidence_snippet: string;
  }>;
  full_text_preview: string;
  filename?: string;
  status?: string;
}

export interface ChatAnswer {
  answer: string;
  retrieved_cases: Array<{ case_id: string; title: string; verdict: string; year: number; relevance: string }>;
  citations: string[];
}

export interface AuthUser {
  username: string;
  role: UserRole;
  email: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
  role: UserRole;
  username: string;
}

function getStoredToken(): string | null {
  if (typeof window === "undefined") {
    return null;
  }

  return window.localStorage.getItem("judicial_ai_token");
}

export function storeAuthToken(token: string) {
  if (typeof window !== "undefined") {
    window.localStorage.setItem("judicial_ai_token", token);
  }
}

export function clearAuthToken() {
  if (typeof window !== "undefined") {
    window.localStorage.removeItem("judicial_ai_token");
  }
}

export function getAuthToken() {
  return getStoredToken();
}

async function requestJson<T>(path: string, init?: RequestInit): Promise<T> {
  const token = getStoredToken();
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(init?.headers ?? {}),
    },
    ...init,
  });

  if (!response.ok) {
    throw new Error(`Request failed: ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export async function fetchDashboard(): Promise<DashboardData> {
  return requestJson<DashboardData>("/analytics/dashboard");
}

export async function login(username: string, password: string): Promise<LoginResponse> {
  const response = await fetch(`${API_BASE_URL}/auth/login`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });

  if (!response.ok) {
    throw new Error(`Login failed: ${response.status}`);
  }

  return response.json() as Promise<LoginResponse>;
}

export async function fetchCurrentUser(): Promise<AuthUser> {
  return requestJson<AuthUser>("/auth/me");
}

export async function fetchAnalytics(): Promise<AnalyticsData> {
  const [overview, trends, crimeDistribution, ipcFrequency, verdictDistribution, jurisdictionStats, backlogHeatmap] =
    await Promise.all([
      requestJson<Record<string, number>>("/analytics/overview"),
      requestJson<Array<{ year: number; count: number }>>("/analytics/trends"),
      requestJson<Array<{ crime_type: string; count: number }>>("/analytics/crime-distribution"),
      requestJson<Array<{ ipc_section: string; count: number }>>("/analytics/ipc-frequency"),
      requestJson<Array<{ verdict: string; count: number }>>("/analytics/verdict-distribution"),
      requestJson<Array<{ jurisdiction: string; count: number }>>("/analytics/jurisdiction-stats"),
      requestJson<Array<{ year: number; jurisdiction: string; count: number }>>("/analytics/backlog-heatmap"),
    ]);

  return {
    overview,
    trends,
    crime_distribution: crimeDistribution,
    ipc_frequency: ipcFrequency,
    verdict_distribution: verdictDistribution,
    jurisdiction_stats: jurisdictionStats,
    backlog_heatmap: backlogHeatmap,
  };
}

export async function searchCases(query: string, filters?: Record<string, string | number | undefined>) {
  const searchParams = new URLSearchParams();
  if (query) searchParams.set("q", query);
  Object.entries(filters ?? {}).forEach(([key, value]) => {
    if (value !== undefined && value !== "") {
      searchParams.set(key, String(value));
    }
  });
  return requestJson<{ total: number; page: number; results: CaseRecord[] }>(`/cases/search?${searchParams.toString()}`);
}

export async function fetchCase(caseId: string) {
  return requestJson<CaseRecord & { similar_cases?: CaseRecord[] }>(`/cases/${encodeURIComponent(caseId)}`);
}

export async function fetchSimilarCases(caseId: string) {
  return requestJson<{ case_id: string; similar_cases: CaseRecord[] }>(`/cases/similar/${encodeURIComponent(caseId)}`);
}

export async function fetchSuggestions(query: string) {
  return requestJson<{ query: string; suggestions: Array<{ value: string; label: string; category: string }> }>(
    `/cases/suggestions?q=${encodeURIComponent(query)}`
  );
}

export async function summarizeCase(caseId: string) {
  return requestJson<{ summary: string }>("/ai/summarize", {
    method: "POST",
    body: JSON.stringify({ case_id: caseId }),
  });
}

export async function fetchInsights(caseId?: string, text?: string) {
  return requestJson<{ summary: string; recommended_ipc: PdfAnalysis["ipc_sections"]; aggravating_factors: string[]; mitigating_factors: string[]; sentencing_advisory: string; reasoning: string }>(
    "/ai/insights",
    {
      method: "POST",
      body: JSON.stringify({ case_id: caseId, text }),
    }
  );
}

export async function sendChat(question: string, history: Array<{ role: string; content: string }>) {
  return requestJson<ChatAnswer>("/ai/chat", {
    method: "POST",
    body: JSON.stringify({ question, history }),
  });
}

export async function analyzePdf(file: File) {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/upload-pdf`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    throw new Error(`PDF analysis failed: ${response.status}`);
  }

  return response.json() as Promise<PdfAnalysis>;
}

export function downloadJsonReport(filename: string, payload: unknown) {
  const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = filename;
  anchor.click();
  URL.revokeObjectURL(url);
}

export async function downloadPdfReport(payload: unknown) {
  const response = await fetch(`${API_BASE_URL}/reports/pdf`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
      ...(getStoredToken() ? { Authorization: `Bearer ${getStoredToken()}` } : {}),
    },
    body: JSON.stringify(payload),
  });

  if (!response.ok) {
    throw new Error(`PDF export failed: ${response.status}`);
  }

  const blob = await response.blob();
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement("a");
  anchor.href = url;
  anchor.download = "legal-analysis-report.pdf";
  anchor.click();
  URL.revokeObjectURL(url);
}

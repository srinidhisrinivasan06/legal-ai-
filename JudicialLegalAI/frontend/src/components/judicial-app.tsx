"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import {
  analyzePdf,
  fetchAnalytics,
  fetchCase,
  fetchDashboard,
  fetchInsights,
  fetchSimilarCases,
  fetchSuggestions,
  login,
  searchCases,
  sendChat,
  downloadJsonReport,
  downloadPdfReport,
  type AnalyticsData,
  type CaseRecord,
  type DashboardData,
  type PdfAnalysis,
  type UserRole,
} from "@/lib/api";
import { getSessionToken, removeSessionToken, setSessionToken } from "@/lib/auth";

type ViewMode = "dashboard" | "cases" | "upload" | "chat" | "analytics" | "login";

type JudicialAppProps = {
  initialView?: ViewMode;
  selectedCaseId?: string;
};

type Message = { role: "user" | "assistant"; content: string };

const defaultDashboard: DashboardData = {
  overview: { total_cases: 0, pending: 0, convicted: 0, acquitted: 0, avg_resolution_days: 0 },
  recent_activity: [],
  ai_summary: "AI insights will appear after the backend is available.",
};

const defaultAnalytics: AnalyticsData = {
  overview: { total_cases: 0, pending: 0, convicted: 0, acquitted: 0, avg_resolution_days: 0 },
  trends: [],
  crime_distribution: [],
  ipc_frequency: [],
  verdict_distribution: [],
  jurisdiction_stats: [],
  backlog_heatmap: [],
};

const mockCases: CaseRecord[] = [
  {
    case_id: "CASE-2023-00012",
    title: "State vs. Arjun Sharma",
    year: 2023,
    jurisdiction: "Delhi High Court",
    crime_type: "Theft",
    ipc_sections: ["IPC 379", "IPC 411"],
    summary: "The accused was found in possession of stolen mobile devices and cash after a night-time break-in.",
    verdict: "Convicted",
    sentence: "3 years RI with fine",
    similarity_score: 0.91,
  },
  {
    case_id: "CASE-2022-00145",
    title: "State vs. Rakesh Verma",
    year: 2022,
    jurisdiction: "Mumbai High Court",
    crime_type: "Fraud",
    ipc_sections: ["IPC 420", "IPC 468", "IPC 471"],
    summary: "The accused induced investors with forged documents and false assurances regarding a real estate scheme.",
    verdict: "Convicted",
    sentence: "5 years RI with fine",
    similarity_score: 0.87,
  },
  {
    case_id: "CASE-2024-00008",
    title: "State vs. Neha Singh",
    year: 2024,
    jurisdiction: "Supreme Court of India",
    crime_type: "Assault",
    ipc_sections: ["IPC 323", "IPC 34"],
    summary: "A confrontation outside the complainant's residence resulted in bodily injuries supported by medical evidence.",
    verdict: "Partially Convicted",
    sentence: "6 months imprisonment",
    similarity_score: 0.79,
  },
];

const navigation = [
  { id: "dashboard", label: "Dashboard", hint: "Role-based overview" },
  { id: "cases", label: "Case Search", hint: "Semantic search + precedents" },
  { id: "case-detail", label: "Case Viewer", hint: "Judgment reasoning" },
  { id: "upload", label: "PDF Intelligence", hint: "Upload and extract IPC" },
  { id: "chat", label: "AI Chat", hint: "Cited legal answers" },
  { id: "analytics", label: "Analytics", hint: "Trends and heatmaps" },
];

const roleMeta: Record<UserRole, { label: string; description: string }> = {
  judge: { label: "Judge", description: "Decision support, precedent analysis, reasoning summaries" },
  lawyer: { label: "Lawyer", description: "Case search, similar judgments, legal drafting support" },
  admin: { label: "Admin", description: "Audit, usage oversight, and dataset governance" },
};

export function JudicialApp({ initialView = "dashboard", selectedCaseId }: JudicialAppProps) {
  const [theme, setTheme] = useState<"light" | "dark">("light");
  const [role, setRole] = useState<UserRole>("judge");
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [loginUsername, setLoginUsername] = useState("judge_sharma");
  const [loginPassword, setLoginPassword] = useState("judge123");
  const [loginStatus, setLoginStatus] = useState("");
  const [dashboard, setDashboard] = useState<DashboardData>(defaultDashboard);
  const [analytics, setAnalytics] = useState<AnalyticsData>(defaultAnalytics);
  const [query, setQuery] = useState("");
  const [year, setYear] = useState("");
  const [jurisdiction, setJurisdiction] = useState("");
  const [crimeType, setCrimeType] = useState("");
  const [ipcSection, setIpcSection] = useState("");
  const [verdict, setVerdict] = useState("");
  const [searchResults, setSearchResults] = useState<CaseRecord[]>(mockCases);
  const [suggestions, setSuggestions] = useState<Array<{ value: string; label: string; category: string }>>([]);
  const [selectedCase, setSelectedCase] = useState<(CaseRecord & { full_judgment?: string; evidence?: string; similar_cases?: CaseRecord[] }) | null>(null);
  const [insights, setInsights] = useState<{
    summary: string;
    recommended_ipc: PdfAnalysis["ipc_sections"];
    aggravating_factors: string[];
    mitigating_factors: string[];
    sentencing_advisory: string;
    reasoning: string;
  } | null>(null);
  const [chatHistory, setChatHistory] = useState<Message[]>([
    { role: "assistant", content: "Ask about a legal issue, precedent pattern, or IPC section and I will return a cited advisory." },
  ]);
  const [chatQuestion, setChatQuestion] = useState("");
  const [pdfAnalysis, setPdfAnalysis] = useState<PdfAnalysis | null>(null);
  const [pdfPreviewUrl, setPdfPreviewUrl] = useState("");
  const [activeLoading, setActiveLoading] = useState<string | null>(null);
  const [suggestionOpen, setSuggestionOpen] = useState(false);
  const dashboardRef = useRef<HTMLElement | null>(null);
  const casesRef = useRef<HTMLElement | null>(null);
  const detailRef = useRef<HTMLElement | null>(null);
  const uploadRef = useRef<HTMLElement | null>(null);
  const chatRef = useRef<HTMLElement | null>(null);
  const analyticsRef = useRef<HTMLElement | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  const activeViewLabel = roleMeta[role].label;

  useEffect(() => {
    document.documentElement.dataset.theme = theme;
  }, [theme]);

  useEffect(() => {
    setIsAuthenticated(Boolean(getSessionToken()));
  }, []);

  useEffect(() => {
    const loadCoreData = async () => {
      try {
        setDashboard(await fetchDashboard());
      } catch {
        setDashboard(defaultDashboard);
      }

      try {
        setAnalytics(await fetchAnalytics());
      } catch {
        setAnalytics(defaultAnalytics);
      }
    };

    void loadCoreData();
  }, []);

  useEffect(() => {
    const runSearch = async () => {
      if (query.trim().length < 2) {
        setSearchResults(mockCases);
        setSuggestions([]);
        return;
      }

      setActiveLoading("search");
      try {
        const response = await searchCases(query, {
          year: year || undefined,
          jurisdiction: jurisdiction || undefined,
          crime_type: crimeType || undefined,
          ipc_section: ipcSection || undefined,
          verdict: verdict || undefined,
        });
        setSearchResults(response.results.length ? response.results : mockCases);
      } catch {
        const lowered = query.toLowerCase();
        setSearchResults(mockCases.filter((entry) => entry.title.toLowerCase().includes(lowered) || entry.summary.toLowerCase().includes(lowered)));
      } finally {
        setActiveLoading(null);
      }

      try {
        const suggestionResponse = await fetchSuggestions(query);
        setSuggestions(suggestionResponse.suggestions);
        setSuggestionOpen(suggestionResponse.suggestions.length > 0);
      } catch {
        setSuggestions([]);
      }
    };

    const timeout = window.setTimeout(() => {
      void runSearch();
    }, 280);

    return () => window.clearTimeout(timeout);
  }, [query, year, jurisdiction, crimeType, ipcSection, verdict]);

  useEffect(() => {
    if (!selectedCaseId) {
      return;
    }

    const loadSelectedCase = async () => {
      try {
        await openCase(selectedCaseId);
      } catch {
        const fallback = mockCases.find((entry) => entry.case_id === selectedCaseId) ?? mockCases[0];
        await openCase(fallback.case_id);
      }
    };

    void loadSelectedCase();
  }, [selectedCaseId]);

  useEffect(() => {
    const targets: Record<ViewMode, HTMLElement | null> = {
      dashboard: dashboardRef.current,
      cases: casesRef.current,
      upload: uploadRef.current,
      chat: chatRef.current,
      analytics: analyticsRef.current,
      login: dashboardRef.current,
    };

    const target = targets[initialView];
    if (target) {
      target.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [initialView]);

  const insightHighlights = useMemo(() => {
    if (!insights) {
      return [];
    }

    return [
      { label: "Summary", value: insights.summary },
      { label: "Reasoning", value: insights.reasoning },
      { label: "Advisory", value: insights.sentencing_advisory },
    ];
  }, [insights]);

  async function openCase(caseId: string) {
    setActiveLoading(`case-${caseId}`);
    try {
      const payload = await fetchCase(caseId);
      setSelectedCase(payload);
      const insightResponse = await fetchInsights(caseId);
      setInsights(insightResponse);
      const similarResponse = await fetchSimilarCases(caseId);
      setSelectedCase({ ...payload, similar_cases: similarResponse.similar_cases });
      setTimeout(() => detailRef.current?.scrollIntoView({ behavior: "smooth", block: "start" }), 80);
    } finally {
      setActiveLoading(null);
    }
  }

  async function handleChatSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const question = chatQuestion.trim();
    if (!question) {
      return;
    }

    const nextHistory: Message[] = [...chatHistory, { role: "user", content: question }];
    setChatHistory(nextHistory);
    setChatQuestion("");

    try {
      const response = await sendChat(question, nextHistory);
      setChatHistory((current) => [
        ...current,
        {
          role: "assistant",
          content: `${response.answer}${response.citations.length ? `\n\nCitations: ${response.citations.join(", ")}` : ""}`,
        },
      ]);
    } catch {
      setChatHistory((current) => [
        ...current,
        {
          role: "assistant",
          content: "The chat service is unavailable. Use the case search and precedent panels for the current legal context.",
        },
      ]);
    }
  }

  async function handlePdfUpload(file: File) {
    setActiveLoading("pdf");
    const previewUrl = URL.createObjectURL(file);
    setPdfPreviewUrl(previewUrl);

    try {
      const response = await analyzePdf(file);
      setPdfAnalysis(response);
    } catch {
      setPdfAnalysis({
        case_summary: "PDF analysis is unavailable right now. The viewer still shows the uploaded file.",
        crime_classification: "Unknown",
        severity: "Unknown",
        named_entities: { persons: [], locations: [], dates: [] },
        ipc_sections: [],
        full_text_preview: "",
        filename: file.name,
        status: "preview-only",
      });
    } finally {
      setActiveLoading(null);
    }
  }

  function handleDownloadAnalysis() {
    if (!pdfAnalysis) {
      return;
    }

    downloadJsonReport("legal-analysis-report.json", pdfAnalysis);
  }

  async function handleLoginSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setLoginStatus("Signing in...");

    try {
      const response = await login(loginUsername, loginPassword);
      setSessionToken(response.access_token);
      setRole(response.role);
      setIsAuthenticated(true);
      setLoginStatus(`Signed in as ${response.username} (${response.role})`);
    } catch {
      setLoginStatus("Login failed. Use judge_sharma / judge123, lawyer_verma / lawyer123, or admin / admin123.");
    }
  }

  function handleLogout() {
    removeSessionToken();
    setIsAuthenticated(false);
    setLoginStatus("Signed out.");
  }

  const heatmapRows = analytics.backlog_heatmap.slice(0, 10);

  return (
    <div className="judicial-app">
      <div className="app-shell">
        <aside className="sidebar">
          <div className="brand">
            <div className="brand-mark">J</div>
            <div>
              <h1>Judicial Legal AI</h1>
              <p>Decision support for courts and legal teams</p>
            </div>
          </div>

          <div className="role-switch" aria-label="Role selector">
            {(Object.keys(roleMeta) as UserRole[]).map((entry) => (
              <button key={entry} className={`role-pill ${role === entry ? "active" : ""}`} onClick={() => setRole(entry)}>
                {roleMeta[entry].label}
              </button>
            ))}
          </div>

          <div className="panel" style={{ padding: 0, boxShadow: "none", background: "transparent", border: "none" }}>
            <div className="muted" style={{ marginBottom: 10 }}>
              {roleMeta[role].description}
            </div>
            <nav className="nav">
              {navigation.map((item) => (
                <button
                  key={item.id}
                  className="nav-link"
                  onClick={() => {
                    const target =
                      item.id === "dashboard"
                        ? dashboardRef.current
                        : item.id === "cases"
                          ? casesRef.current
                          : item.id === "case-detail"
                            ? detailRef.current
                            : item.id === "upload"
                              ? uploadRef.current
                              : item.id === "chat"
                                ? chatRef.current
                                : analyticsRef.current;
                    target?.scrollIntoView({ behavior: "smooth", block: "start" });
                  }}
                >
                  <span>{item.label}</span>
                  <small>{item.hint}</small>
                </button>
              ))}
            </nav>
          </div>

          <div className="sidebar-footer">
            <button className="button ghost" onClick={() => setTheme((current) => (current === "light" ? "dark" : "light"))}>
              Toggle {theme === "light" ? "dark" : "light"} mode
            </button>
            <button className="button ghost" onClick={handleLogout}>
              Logout
            </button>
            <button className="button primary" onClick={() => dashboardRef.current?.scrollIntoView({ behavior: "smooth" })}>
              Open dashboard
            </button>
          </div>
        </aside>

        <main className="content">
          {!isAuthenticated || initialView === "login" ? (
            <section className="panel section-anchor" ref={dashboardRef as never} id="login">
              <div className="panel-header">
                <div>
                  <div className="section-title">Secure login</div>
                  <div className="section-subtitle">Mock authentication for judge, lawyer, and admin roles</div>
                </div>
                <span className="badge">JWT session</span>
              </div>
              <div className="analysis-grid">
                <form className="surface chat-form" onSubmit={handleLoginSubmit}>
                  <input className="search-input" value={loginUsername} onChange={(event) => setLoginUsername(event.target.value)} placeholder="Username" />
                  <input className="search-input" type="password" value={loginPassword} onChange={(event) => setLoginPassword(event.target.value)} placeholder="Password" />
                  <button className="button primary" type="submit">Sign in</button>
                  {loginStatus ? <div className="small">{loginStatus}</div> : null}
                </form>

                <div className="surface">
                  <div className="analysis-title">Mock accounts</div>
                  <div className="analysis-list" style={{ marginTop: 12 }}>
                    <div className="analysis-card">
                      <strong>Judge</strong>
                      <p className="analysis-note">judge_sharma / judge123</p>
                    </div>
                    <div className="analysis-card">
                      <strong>Lawyer</strong>
                      <p className="analysis-note">lawyer_verma / lawyer123</p>
                    </div>
                    <div className="analysis-card">
                      <strong>Admin</strong>
                      <p className="analysis-note">admin / admin123</p>
                    </div>
                  </div>
                </div>
              </div>
            </section>
          ) : null}

          <section className="hero section-anchor" ref={dashboardRef as never} id="dashboard">
            <div>
              <div className="badge success">Role-based {activeViewLabel} workspace</div>
              <h2>AI-powered judicial decision support with explainable legal reasoning.</h2>
              <p>
                Search cases, review judgments, extract IPC sections from PDFs, compare similar precedents, and generate
                advisory insights that always remain under judicial control.
              </p>
              <div className="hero-actions">
                <button className="button primary" onClick={() => casesRef.current?.scrollIntoView({ behavior: "smooth" })}>
                  Search cases
                </button>
                <button className="button" onClick={() => uploadRef.current?.scrollIntoView({ behavior: "smooth" })}>
                  Analyze PDF
                </button>
                <button className="button" onClick={() => chatRef.current?.scrollIntoView({ behavior: "smooth" })}>
                  Ask AI assistant
                </button>
              </div>
            </div>

            <div className="surface">
              <div className="panel-header" style={{ marginBottom: 10 }}>
                <div>
                  <div className="section-title">AI insight summary</div>
                  <div className="section-subtitle">Backend-derived overview for the current role</div>
                </div>
                <span className="confidence">Advisory only</span>
              </div>
              <p className="case-summary">{dashboard.ai_summary}</p>
              <div className="meta-grid" style={{ marginTop: 16 }}>
                <div>
                  <div className="small">Total cases</div>
                  <strong>{dashboard.overview.total_cases.toLocaleString()}</strong>
                </div>
                <div>
                  <div className="small">Pending</div>
                  <strong>{dashboard.overview.pending.toLocaleString()}</strong>
                </div>
                <div>
                  <div className="small">Avg. resolution</div>
                  <strong>{dashboard.overview.avg_resolution_days} days</strong>
                </div>
              </div>
            </div>
          </section>

          <section className="panel" id="stats">
            <div className="stats-grid">
              <div className="stat-card">
                <div className="stat-label">Total cases</div>
                <div className="stat-value">{dashboard.overview.total_cases.toLocaleString()}</div>
                <div className="stat-footnote">Backed by searchable mock case records</div>
              </div>
              <div className="stat-card">
                <div className="stat-label">Pending matters</div>
                <div className="stat-value">{dashboard.overview.pending.toLocaleString()}</div>
                <div className="stat-footnote">Track backlog and aged cases</div>
              </div>
              <div className="stat-card">
                <div className="stat-label">Convictions</div>
                <div className="stat-value">{dashboard.overview.convicted.toLocaleString()}</div>
                <div className="stat-footnote">Highlighting sentence patterns</div>
              </div>
              <div className="stat-card">
                <div className="stat-label">Acquittals</div>
                <div className="stat-value">{dashboard.overview.acquitted.toLocaleString()}</div>
                <div className="stat-footnote">Useful for outcome comparison</div>
              </div>
            </div>
          </section>

          <section className="panel section-anchor" ref={casesRef as never} id="cases">
            <div className="panel-header">
              <div>
                <div className="section-title">Case search engine</div>
                <div className="section-subtitle">Search by case ID, party, keyword, IPC section, crime type, or verdict</div>
              </div>
              <div className="toolbar">
                <span className="badge">Semantic ranking</span>
                <span className="badge">IPC-aware filters</span>
                <span className="badge">Similarity scores</span>
              </div>
            </div>

            <div className="search-grid">
              <div className="surface">
                <div className="stack">
                  <div style={{ position: "relative" }}>
                    <input
                      className="search-input"
                      placeholder="Search cases, parties, IPC sections, or keywords"
                      value={query}
                      onChange={(event) => setQuery(event.target.value)}
                      onFocus={() => setSuggestionOpen(suggestions.length > 0)}
                    />
                    {suggestionOpen && suggestions.length > 0 ? (
                      <div className="surface" style={{ position: "absolute", zIndex: 5, left: 0, right: 0, top: "calc(100% + 8px)" }}>
                        <div className="small" style={{ marginBottom: 8 }}>
                          Suggestions
                        </div>
                        <div className="stack">
                          {suggestions.map((item) => (
                            <button
                              key={item.value}
                              className="nav-link"
                              onClick={() => {
                                setQuery(item.value);
                                setSuggestionOpen(false);
                              }}
                            >
                              <span>{item.label}</span>
                              <small>{item.category}</small>
                            </button>
                          ))}
                        </div>
                      </div>
                    ) : null}
                  </div>

                  <div className="filters">
                    <input className="search-input" style={{ maxWidth: 180 }} placeholder="Year" value={year} onChange={(event) => setYear(event.target.value)} />
                    <input className="search-input" style={{ maxWidth: 240 }} placeholder="Jurisdiction" value={jurisdiction} onChange={(event) => setJurisdiction(event.target.value)} />
                    <input className="search-input" style={{ maxWidth: 180 }} placeholder="Crime type" value={crimeType} onChange={(event) => setCrimeType(event.target.value)} />
                    <input className="search-input" style={{ maxWidth: 180 }} placeholder="IPC section" value={ipcSection} onChange={(event) => setIpcSection(event.target.value)} />
                    <input className="search-input" style={{ maxWidth: 180 }} placeholder="Verdict" value={verdict} onChange={(event) => setVerdict(event.target.value)} />
                  </div>

                  <div className="search-results">
                    {(activeLoading === "search" ? mockCases : searchResults).map((entry) => (
                      <button key={entry.case_id} className="case-card" onClick={() => void openCase(entry.case_id)}>
                        <div className="card-row" style={{ justifyContent: "space-between", alignItems: "center" }}>
                          <div>
                            <h4>{entry.title}</h4>
                            <div className="card-meta">
                              {entry.case_id} · {entry.jurisdiction} · {entry.year}
                            </div>
                          </div>
                          <span className={`badge ${entry.verdict === "Convicted" ? "success" : entry.verdict === "Acquitted" ? "" : "warning"}`}>
                            {entry.similarity_score ? `${Math.round(entry.similarity_score * 100)}% match` : entry.verdict}
                          </span>
                        </div>
                        <p className="case-summary">{entry.summary}</p>
                        <div className="case-meta">
                          {entry.ipc_sections.map((section) => (
                            <span key={section} className="section-tag">
                              {section}
                            </span>
                          ))}
                        </div>
                      </button>
                    ))}
                  </div>
                </div>
              </div>

              <div className="surface">
                <div className="panel-header" style={{ marginBottom: 12 }}>
                  <div>
                    <div className="section-title">Role dashboard</div>
                    <div className="section-subtitle">Current workspace for {roleMeta[role].label.toLowerCase()}</div>
                  </div>
                </div>
                <div className="analysis-list">
                  <div className="analysis-card">
                    <div className="analysis-title">Recent activity</div>
                    {dashboard.recent_activity.length ? (
                      dashboard.recent_activity.map((item) => (
                        <div key={item.case_id} className="message" style={{ marginTop: 10 }}>
                          <strong>{item.action}</strong>
                          <p>{item.title}</p>
                          <div className="small">{item.case_id}</div>
                        </div>
                      ))
                    ) : (
                      <p className="muted">Recent case actions will appear here when the backend returns data.</p>
                    )}
                  </div>
                </div>
              </div>
            </div>
          </section>

          <section className="panel section-anchor" ref={detailRef as never} id="case-detail">
            <div className="panel-header">
              <div>
                <div className="section-title">Case details viewer</div>
                <div className="section-subtitle">Narrative, evidence, verdict, and explainable AI breakdown</div>
              </div>
              {selectedCase ? <span className="badge success">Loaded {selectedCase.case_id}</span> : <span className="badge">No case selected</span>}
            </div>

            {selectedCase ? (
              <div className="analysis-grid">
                <div className="surface">
                  <h3 className="analysis-title">{selectedCase.title}</h3>
                  <div className="card-meta" style={{ margin: "8px 0 14px" }}>
                    {selectedCase.case_id} · {selectedCase.jurisdiction} · {selectedCase.year}
                  </div>
                  <p className="case-summary">{selectedCase.full_judgment ?? selectedCase.summary}</p>
                  <div className="meta-grid" style={{ marginTop: 18 }}>
                    <div>
                      <div className="small">Verdict</div>
                      <strong>{selectedCase.verdict}</strong>
                    </div>
                    <div>
                      <div className="small">Sentence</div>
                      <strong>{selectedCase.sentence ?? "Pending"}</strong>
                    </div>
                    <div>
                      <div className="small">Crime type</div>
                      <strong>{selectedCase.crime_type}</strong>
                    </div>
                  </div>
                  <div style={{ marginTop: 16 }}>
                    <div className="small" style={{ marginBottom: 8 }}>
                      IPC sections
                    </div>
                    <div className="case-meta">
                      {selectedCase.ipc_sections.map((section) => (
                        <span key={section} className="section-tag">
                          {section}
                        </span>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="surface">
                  <div className="analysis-title">AI legal reasoning</div>
                  <div className="analysis-list" style={{ marginTop: 10 }}>
                    {insightHighlights.map((item) => (
                      <div key={item.label} className="analysis-card">
                        <div className="small">{item.label}</div>
                        <div className="case-summary">{item.value}</div>
                      </div>
                    ))}
                  </div>
                  <div style={{ marginTop: 14 }}>
                    <div className="small">Similar cases</div>
                    <div className="stack" style={{ marginTop: 8 }}>
                      {(selectedCase.similar_cases ?? []).slice(0, 5).map((entry) => (
                        <button key={entry.case_id} className="nav-link" onClick={() => void openCase(entry.case_id)}>
                          <span>{entry.title}</span>
                          <small>{entry.similarity_score ? `${Math.round(entry.similarity_score * 100)}%` : entry.verdict}</small>
                        </button>
                      ))}
                    </div>
                  </div>
                </div>
              </div>
            ) : (
              <p className="muted">Open a case from the search results to see the judgment text, similar precedents, and AI reasoning.</p>
            )}
          </section>

          <section className="panel section-anchor" ref={uploadRef as never} id="upload">
            <div className="panel-header">
              <div>
                <div className="section-title">PDF legal intelligence</div>
                <div className="section-subtitle">Drag and drop a judgment, FIR, or petition to extract text and IPC sections</div>
              </div>
              {pdfAnalysis ? (
                <div className="inline-actions">
                  <button className="button" onClick={handleDownloadAnalysis}>Download JSON report</button>
                  <button className="button" onClick={() => void downloadPdfReport(pdfAnalysis)}>Download PDF report</button>
                </div>
              ) : null}
            </div>

            <div className="analysis-grid">
              <div className="upload-zone">
                <input
                  ref={fileInputRef}
                  type="file"
                  accept="application/pdf"
                  hidden
                  onChange={(event) => {
                    const file = event.target.files?.[0];
                    if (file) {
                      void handlePdfUpload(file);
                    }
                  }}
                />
                <div
                  className="upload-viewer"
                  onDragOver={(event) => event.preventDefault()}
                  onDrop={(event) => {
                    event.preventDefault();
                    const file = event.dataTransfer.files?.[0];
                    if (file) {
                      void handlePdfUpload(file);
                    }
                  }}
                >
                  {pdfPreviewUrl ? <iframe title="PDF preview" src={pdfPreviewUrl} /> : <div style={{ padding: 24 }} className="muted">Drop a PDF here or choose a file to preview the legal document.</div>}
                </div>
                <div className="inline-actions" style={{ marginTop: 12 }}>
                  <button className="button primary" onClick={() => fileInputRef.current?.click()}>
                    Choose PDF
                  </button>
                  <span className="badge">AI analyzing legal document…</span>
                  {activeLoading === "pdf" ? <span className="badge warning">Processing</span> : null}
                </div>
              </div>

              <div className="surface">
                <div className="analysis-title">Analysis panel</div>
                {pdfAnalysis ? (
                  <div className="analysis-list" style={{ marginTop: 12 }}>
                    <div className="analysis-card">
                      <div className="small">Case summary</div>
                      <div className="case-summary">{pdfAnalysis.case_summary}</div>
                    </div>
                    <div className="analysis-card">
                      <div className="small">Detected crime</div>
                      <div className="case-summary">{pdfAnalysis.crime_classification}</div>
                    </div>
                    <div className="analysis-card">
                      <div className="small">Severity</div>
                      <div className="case-summary">{pdfAnalysis.severity}</div>
                    </div>
                    <div className="analysis-card">
                      <div className="small">IPC recommendations</div>
                      <div className="confidence-list" style={{ marginTop: 10 }}>
                        {pdfAnalysis.ipc_sections.map((section) => (
                          <div key={section.section} className="analysis-card">
                            <div className="row" style={{ justifyContent: "space-between" }}>
                              <strong>{section.section} – {section.title}</strong>
                              <span className="confidence">{Math.round(section.confidence * 100)}%</span>
                            </div>
                            <p className="analysis-note">{section.reasoning}</p>
                            <div className="small">Evidence: {section.evidence_snippet}</div>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>
                ) : (
                  <p className="muted">Upload a document to see structured extraction, crime classification, IPC prediction, and explainable evidence snippets.</p>
                )}
              </div>
            </div>
          </section>

          <section className="panel section-anchor" ref={chatRef as never} id="chat">
            <div className="panel-header">
              <div>
                <div className="section-title">AI legal chat assistant</div>
                <div className="section-subtitle">RAG-style assistant with case citations and advisory language</div>
              </div>
              <span className="badge warning">Always cite case IDs</span>
            </div>

            <div className="analysis-grid">
              <div className="surface">
                <div className="chat-thread">
                  {chatHistory.map((message, index) => (
                    <div key={`${message.role}-${index}`} className={`message ${message.role}`}>
                      <strong>{message.role === "user" ? "You" : "AI Assistant"}</strong>
                      <p>{message.content}</p>
                    </div>
                  ))}
                </div>
                <form className="chat-form" onSubmit={handleChatSubmit}>
                  <textarea
                    className="textarea"
                    rows={4}
                    placeholder="Ask a legal question, request precedent analysis, or compare IPC sections"
                    value={chatQuestion}
                    onChange={(event) => setChatQuestion(event.target.value)}
                  />
                  <button className="button primary" type="submit">
                    Send question
                  </button>
                </form>
              </div>

              <div className="surface">
                <div className="analysis-title">Open issue tracker</div>
                <div className="analysis-list" style={{ marginTop: 12 }}>
                  <div className="analysis-card">
                    <div className="small">RAG status</div>
                    <p className="analysis-note">The assistant uses retrieved case records and legal knowledge snippets, then marks the answer as advisory only.</p>
                  </div>
                  <div className="analysis-card">
                    <div className="small">Citation policy</div>
                    <p className="analysis-note">Every answer should reference case IDs whenever a match exists to preserve traceability.</p>
                  </div>
                </div>
              </div>
            </div>
          </section>

          <section className="panel section-anchor" ref={analyticsRef as never} id="analytics">
            <div className="panel-header">
              <div>
                <div className="section-title">Analytics dashboard</div>
                <div className="section-subtitle">Case trends, IPC frequency, sentencing patterns, and backlog heatmaps</div>
              </div>
              <span className="badge">Mock decision telemetry</span>
            </div>

            <div className="analytics-grid">
              <div className="chart-card surface">
                <div className="chart-title">Case trends by year</div>
                <div className="chart-bars" style={{ marginTop: 14 }}>
                  {analytics.trends.slice(-8).map((item) => (
                    <div key={item.year} className="chart-bar">
                      <div className="row" style={{ justifyContent: "space-between" }}>
                        <span>{item.year}</span>
                        <span className="small">{item.count}</span>
                      </div>
                      <div className="chart-track">
                        <div className="chart-fill" style={{ width: `${Math.min(100, item.count)}%` }} />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="chart-card surface">
                <div className="chart-title">IPC frequency</div>
                <div className="chart-bars" style={{ marginTop: 14 }}>
                  {analytics.ipc_frequency.slice(0, 8).map((item) => (
                    <div key={item.ipc_section} className="chart-bar">
                      <div className="row" style={{ justifyContent: "space-between" }}>
                        <span>{item.ipc_section}</span>
                        <span className="small">{item.count}</span>
                      </div>
                      <div className="chart-track">
                        <div className="chart-fill" style={{ width: `${Math.min(100, item.count)}%` }} />
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="chart-card surface">
                <div className="chart-title">Verdict distribution</div>
                <div className="analysis-list" style={{ marginTop: 14 }}>
                  {analytics.verdict_distribution.map((item) => (
                    <div key={item.verdict} className="row" style={{ justifyContent: "space-between" }}>
                      <span>{item.verdict}</span>
                      <span className="badge">{item.count}</span>
                    </div>
                  ))}
                </div>
              </div>

              <div className="chart-card surface">
                <div className="chart-title">Backlog heatmap</div>
                <div className="analysis-list" style={{ marginTop: 14 }}>
                  {heatmapRows.map((item) => (
                    <div key={`${item.year}-${item.jurisdiction}`} className="row" style={{ justifyContent: "space-between" }}>
                      <span>{item.jurisdiction}</span>
                      <span className="badge warning">
                        {item.year}: {item.count}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </section>
        </main>
      </div>

      <button className="floating-chat" onClick={() => chatRef.current?.scrollIntoView({ behavior: "smooth" })}>
        Open AI assistant
      </button>
    </div>
  );
}

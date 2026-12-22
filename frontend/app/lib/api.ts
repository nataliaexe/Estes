const API = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api/v1";

async function fetcher<T>(path: string, opts?: RequestInit): Promise<T> {
  const r = await fetch(`${API}${path}`, {
    ...opts,
    headers: { "Content-Type": "application/json", ...opts?.headers },
  });
  if (!r.ok) throw new Error(`API ${r.status}: ${await r.text()}`);
  return r.json();
}

import type { Case, Evidence, Material, Hypothesis, Protocol } from "./types";

interface SearchResult {
  title: string;
  authors: string[];
  year?: number;
  doi?: string;
  abstract?: string;
  url?: string;
  source: string;
  journal?: string;
  citations?: number;
  evidence?: Record<string, unknown>;
  paper_id?: string;
}

export const api = {
  cases: {
    list: (params?: { status?: string; problem_type?: string; limit?: number; offset?: number }) => {
      const q = new URLSearchParams(params as Record<string, string>).toString();
      return fetcher<Case[]>(`/cases${q ? `?${q}` : ""}`);
    },
    get: (id: string) => fetcher<Case>(`/cases/${id}`),
    create: (data: {
      title: string;
      location: string;
      problem_type: string;
      summary: string;
      status?: string;
    }) =>
      fetcher<Case>("/cases", {
        method: "POST",
        body: JSON.stringify(data),
      }),
    update: (id: string, data: Partial<Case>) =>
      fetcher<Case>(`/cases/${id}`, {
        method: "PUT",
        body: JSON.stringify(data),
      }),
  },
  evidence: {
    listByCase: (caseId: string, limit?: number, offset?: number) => {
      const params = new URLSearchParams();
      if (limit) params.append("limit", limit.toString());
      if (offset) params.append("offset", offset.toString());
      return fetcher<Evidence[]>(`/evidence/case/${caseId}${params ? `?${params}` : ""}`);
    },
    get: (id: string) => fetcher<Evidence>(`/evidence/${id}`),
    create: (data: Evidence) =>
      fetcher<Evidence>("/evidence", {
        method: "POST",
        body: JSON.stringify(data),
      }),
  },
  materials: {
    listByCase: (caseId: string, limit?: number, offset?: number) => {
      const params = new URLSearchParams();
      if (limit) params.append("limit", limit.toString());
      if (offset) params.append("offset", offset.toString());
      return fetcher<Material[]>(`/materials/case/${caseId}${params ? `?${params}` : ""}`);
    },
    get: (id: string) => fetcher<Material>(`/materials/${id}`),
    create: (data: Material) =>
      fetcher<Material>("/materials", {
        method: "POST",
        body: JSON.stringify(data),
      }),
  },
  hypotheses: {
    listByCase: (caseId: string, limit?: number, offset?: number) => {
      const params = new URLSearchParams();
      if (limit) params.append("limit", limit.toString());
      if (offset) params.append("offset", offset.toString());
      return fetcher<Hypothesis[]>(`/hypotheses/case/${caseId}${params ? `?${params}` : ""}`);
    },
    get: (id: string) => fetcher<Hypothesis>(`/hypotheses/${id}`),
    create: (data: Hypothesis) =>
      fetcher<Hypothesis>("/hypotheses", {
        method: "POST",
        body: JSON.stringify(data),
      }),
  },
  protocols: {
    listByCase: (caseId: string, limit?: number, offset?: number) => {
      const params = new URLSearchParams();
      if (limit) params.append("limit", limit.toString());
      if (offset) params.append("offset", offset.toString());
      return fetcher<Protocol[]>(`/protocols/case/${caseId}${params ? `?${params}` : ""}`);
    },
    get: (id: string) => fetcher<Protocol>(`/protocols/${id}`),
    create: (data: Protocol) =>
      fetcher<Protocol>("/protocols", {
        method: "POST",
        body: JSON.stringify(data),
      }),
  },
  search: {
    scientific: (query: string, caseId?: string) =>
      fetcher<{ query: string; results: SearchResult[]; total: number }>("/search/scientific", {
        method: "POST",
        body: JSON.stringify({ query, case_id: caseId }),
      }),
  },
};

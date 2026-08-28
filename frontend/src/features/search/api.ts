import { apiFetch } from "@/lib/api-client";

export interface SearchResult {
  type: "project" | "task" | "bug" | "test_case";
  id: string;
  title: string;
  subtitle: string;
  project_id: string | null;
}

export function search(query: string) {
  return apiFetch<SearchResult[]>(`/search?q=${encodeURIComponent(query)}`);
}

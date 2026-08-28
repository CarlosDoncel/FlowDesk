import { apiFetch } from "@/lib/api-client";
import { Bug, BugStatus } from "@/types";

export function listBugs(projectId?: string) {
  const query = projectId ? `?project_id=${projectId}` : "";
  return apiFetch<Bug[]>(`/bugs${query}`);
}

export function createBug(data: {
  title: string;
  project_id: string;
  description?: string;
  severity?: string;
  priority?: string;
  environment?: string;
}) {
  return apiFetch<Bug>("/bugs", { method: "POST", body: data });
}

export function updateBugStatus(bugId: string, status: BugStatus) {
  return apiFetch<Bug>(`/bugs/${bugId}/status`, { method: "PATCH", body: { status } });
}

export function deleteBug(bugId: string) {
  return apiFetch<void>(`/bugs/${bugId}`, { method: "DELETE" });
}

import { apiFetch } from "@/lib/api-client";
import { Project } from "@/types";

export function listProjects() {
  return apiFetch<Project[]>("/projects");
}

export function getProject(id: string) {
  return apiFetch<Project>(`/projects/${id}`);
}

export function createProject(data: { name: string; description?: string }) {
  return apiFetch<Project>("/projects", { method: "POST", body: data });
}

export function updateProject(id: string, data: Partial<Pick<Project, "name" | "description" | "progress">>) {
  return apiFetch<Project>(`/projects/${id}`, { method: "PUT", body: data });
}

export function getProjectHealth(id: string) {
  return apiFetch<{
    health: "healthy" | "at_risk" | "critical";
    reasons: string[];
    suggested_action: string | null;
  }>(`/projects/${id}/health`);
}

export interface ProjectMember {
  id: string;
  user_id: string;
  name: string;
  email: string;
  role_in_project: string;
}

export function listMembers(projectId: string) {
  return apiFetch<ProjectMember[]>(`/projects/${projectId}/members`);
}

export function inviteMember(projectId: string, email: string) {
  return apiFetch<ProjectMember>(`/projects/${projectId}/members`, {
    method: "POST",
    body: { email },
  });
}

export function deleteProject(id: string) {
  return apiFetch<void>(`/projects/${id}`, { method: "DELETE" });
}

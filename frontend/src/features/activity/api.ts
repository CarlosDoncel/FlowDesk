import { apiFetch } from "@/lib/api-client";

export interface ActivityEvent {
  id: string;
  project_id: string;
  user_id: string;
  action: string;
  entity_type: string;
  entity_id: string;
  created_at: string;
}

export function listActivity(projectId: string, limit = 30) {
  return apiFetch<ActivityEvent[]>(`/activity?project_id=${projectId}&limit=${limit}`);
}

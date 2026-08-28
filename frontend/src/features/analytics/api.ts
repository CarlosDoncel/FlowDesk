import { apiFetch } from "@/lib/api-client";

export interface ProjectAnalytics {
  tasks_completed_last_7_days: { date: string; count: number }[];
  tasks_by_status: Record<string, number>;
  bugs_by_severity: Record<string, number>;
  open_bugs_count: number;
  test_pass_rate: number | null;
  total_test_cases: number;
}

export function getProjectAnalytics(projectId: string) {
  return apiFetch<ProjectAnalytics>(`/analytics/project/${projectId}`);
}

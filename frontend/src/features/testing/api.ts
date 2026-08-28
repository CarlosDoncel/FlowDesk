import { apiFetch } from "@/lib/api-client";

export type TestCaseStatus = "not_run" | "passed" | "failed" | "blocked";
export type TestCasePriority = "low" | "medium" | "high" | "critical";

export interface TestCase {
  id: string;
  project_id: string;
  title: string;
  description: string;
  preconditions: string;
  steps: string;
  expected_result: string;
  priority: TestCasePriority;
  status: TestCaseStatus;
}

export interface TestRun {
  id: string;
  project_id: string;
  suite_name: string;
  total_tests: number;
  passed: number;
  failed: number;
  executed_at: string;
  triggered_by: string | null;
}

export function listTestCases(projectId: string) {
  return apiFetch<TestCase[]>(`/tests/cases?project_id=${projectId}`);
}

export function createTestCase(data: {
  title: string;
  project_id: string;
  steps?: string;
  expected_result?: string;
}) {
  return apiFetch<TestCase>("/tests/cases", { method: "POST", body: data });
}

export function updateTestCaseStatus(id: string, status: TestCaseStatus) {
  return apiFetch<TestCase>(`/tests/cases/${id}/status`, { method: "PATCH", body: { status } });
}

export function listTestRuns(projectId: string) {
  return apiFetch<TestRun[]>(`/tests/runs?project_id=${projectId}`);
}

export function latestRunPerSuite(projectId: string) {
  return apiFetch<TestRun[]>(`/tests/runs/latest-per-suite?project_id=${projectId}`);
}

export function createTestRun(data: {
  project_id: string;
  suite_name: string;
  total_tests: number;
  passed: number;
  failed: number;
}) {
  return apiFetch<TestRun>("/tests/run", { method: "POST", body: data });
}

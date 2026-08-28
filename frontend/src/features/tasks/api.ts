import { apiFetch } from "@/lib/api-client";
import { Task, TaskStatus } from "@/types";

export function listTasks(projectId?: string) {
  const query = projectId ? `?project_id=${projectId}` : "";
  return apiFetch<Task[]>(`/tasks${query}`);
}

export function createTask(data: {
  title: string;
  project_id: string;
  description?: string;
  priority?: string;
  assignee_id?: string;
}) {
  return apiFetch<Task>("/tasks", { method: "POST", body: data });
}

export function updateTaskStatus(taskId: string, status: TaskStatus) {
  return apiFetch<Task>(`/tasks/${taskId}/status`, { method: "PATCH", body: { status } });
}

export function deleteTask(taskId: string) {
  return apiFetch<void>(`/tasks/${taskId}`, { method: "DELETE" });
}

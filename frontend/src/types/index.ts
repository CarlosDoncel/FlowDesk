export type UserRole = "admin" | "developer" | "qa" | "viewer";

export interface User {
  id: string;
  name: string;
  email: string;
  role: UserRole;
  avatarUrl?: string;
}

export interface Project {
  id: string;
  name: string;
  description: string;
  status: "active" | "at_risk" | "critical" | "archived";
  progress: number; // 0-100
  owner_id: string;
}

export type TaskStatus = "todo" | "in_progress" | "review" | "done";
export type Priority = "low" | "medium" | "high" | "critical";

export interface Task {
  id: string;
  project_id: string;
  title: string;
  description: string;
  status: TaskStatus;
  priority: Priority;
  assignee_id?: string | null;
  due_date?: string | null;
}

export type BugSeverity = "low" | "medium" | "high" | "critical";
export type BugStatus = "open" | "in_progress" | "fixed" | "retest" | "closed";

export interface Bug {
  id: string;
  project_id: string;
  title: string;
  description: string;
  severity: BugSeverity;
  priority: "P1" | "P2" | "P3" | "P4";
  status: BugStatus;
  environment: string;
  reported_by: string;
  assignee_id?: string | null;
}

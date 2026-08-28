import { useState, FormEvent } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { SquareCheckBig } from "lucide-react";
import * as tasksApi from "@/features/tasks/api";
import * as projectsApi from "@/features/projects/api";
import { TaskStatus } from "@/types";

const COLUMNS: { key: TaskStatus; label: string }[] = [
  { key: "todo", label: "To Do" },
  { key: "in_progress", label: "In Progress" },
  { key: "review", label: "Review" },
  { key: "done", label: "Done" },
];

const NEXT_STATUS: Record<TaskStatus, TaskStatus | null> = {
  todo: "in_progress",
  in_progress: "review",
  review: "done",
  done: null,
};

const priorityTone = {
  low: "neutral",
  medium: "brand",
  high: "warning",
  critical: "danger",
} as const;

function initialsOf(name: string): string {
  return name
    .split(" ")
    .map((p) => p[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();
}

export function TasksPage() {
  const queryClient = useQueryClient();
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [isCreating, setIsCreating] = useState(false);
  const [title, setTitle] = useState("");
  const [assigneeId, setAssigneeId] = useState("");

  const { data: projects } = useQuery({
    queryKey: ["projects"],
    queryFn: projectsApi.listProjects,
  });

  const activeProjectId = selectedProjectId || projects?.[0]?.id || "";

  const { data: tasks, isLoading } = useQuery({
    queryKey: ["tasks", activeProjectId],
    queryFn: () => tasksApi.listTasks(activeProjectId),
    enabled: !!activeProjectId,
  });

  const { data: members } = useQuery({
    queryKey: ["project-members", activeProjectId],
    queryFn: () => projectsApi.listMembers(activeProjectId),
    enabled: !!activeProjectId,
  });

  const membersById = new Map((members ?? []).map((m) => [m.user_id, m]));

  const createMutation = useMutation({
    mutationFn: tasksApi.createTask,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tasks", activeProjectId] });
      queryClient.invalidateQueries({ queryKey: ["project-health", activeProjectId] });
      queryClient.invalidateQueries({ queryKey: ["notifications-unread-count"] });
      setIsCreating(false);
      setTitle("");
      setAssigneeId("");
    },
  });

  const statusMutation = useMutation({
    mutationFn: ({ taskId, status }: { taskId: string; status: TaskStatus }) =>
      tasksApi.updateTaskStatus(taskId, status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["tasks", activeProjectId] });
      queryClient.invalidateQueries({ queryKey: ["project-health", activeProjectId] });
    },
  });

  function handleCreate(e: FormEvent) {
    e.preventDefault();
    if (!title.trim() || !activeProjectId) return;
    createMutation.mutate({
      title,
      project_id: activeProjectId,
      ...(assigneeId ? { assignee_id: assigneeId } : {}),
    });
  }

  if (projects && projects.length === 0) {
    return (
      <EmptyState
        icon={SquareCheckBig}
        title="No projects yet"
        description="Create a project first — tasks live inside a project."
      />
    );
  }

  return (
    <div className="flex h-full flex-col space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-xl font-semibold text-text-primary">Tasks</h2>
          <select
            value={activeProjectId}
            onChange={(e) => setSelectedProjectId(e.target.value)}
            className="mt-1 rounded-md border border-border bg-bg-elevated px-2 py-1 text-sm text-text-secondary focus:outline-none"
          >
            {projects?.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </div>
        <Button size="sm" onClick={() => setIsCreating((v) => !v)} disabled={!activeProjectId}>
          <Plus size={15} /> New task
        </Button>
      </div>

      {isCreating && (
        <Card className="p-4">
          <form onSubmit={handleCreate} className="flex flex-wrap gap-2">
            <input
              autoFocus
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Task title…"
              className="flex-1 rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus:outline-none"
            />
            <select
              value={assigneeId}
              onChange={(e) => setAssigneeId(e.target.value)}
              className="rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-secondary focus:outline-none"
            >
              <option value="">Unassigned</option>
              {members?.map((m) => (
                <option key={m.user_id} value={m.user_id}>
                  {m.name}
                </option>
              ))}
            </select>
            <Button type="submit" size="sm" disabled={createMutation.isPending}>
              Add
            </Button>
            <Button type="button" variant="secondary" size="sm" onClick={() => setIsCreating(false)}>
              Cancel
            </Button>
          </form>
          {members && members.length <= 1 && (
            <p className="mt-2 text-xs text-text-muted">
              You're the only member of this project — invite teammates from the Projects tab to assign tasks to them.
            </p>
          )}
        </Card>
      )}

      {isLoading && <p className="text-sm text-text-muted">Loading tasks…</p>}

      <div className="grid flex-1 grid-cols-1 gap-4 overflow-x-auto sm:grid-cols-2 xl:grid-cols-4">
        {COLUMNS.map((col) => {
          const items = (tasks ?? []).filter((t) => t.status === col.key);
          return (
            <div key={col.key} className="flex min-w-[260px] flex-col rounded-xl bg-bg-surface/60">
              <div className="flex items-center justify-between px-3 py-2.5">
                <span className="text-xs font-semibold uppercase tracking-wide text-text-secondary">
                  {col.label}
                </span>
                <span className="rounded-full bg-bg-elevated px-1.5 py-0.5 font-mono text-[11px] text-text-muted">
                  {items.length}
                </span>
              </div>
              <div className="flex-1 space-y-2 px-2 pb-2">
                {items.map((t) => {
                  const next = NEXT_STATUS[t.status];
                  const assignee = t.assignee_id ? membersById.get(t.assignee_id) : undefined;
                  return (
                    <Card key={t.id} className="p-3 hover:border-brand-500/40">
                      <p className="text-sm font-medium text-text-primary">{t.title}</p>
                      <div className="mt-2.5 flex items-center justify-between">
                        <Badge tone={priorityTone[t.priority]}>{t.priority}</Badge>
                        {assignee ? (
                          <div
                            title={assignee.name}
                            className="flex h-5 w-5 items-center justify-center rounded-full bg-brand-500/20 text-[9px] font-semibold text-brand-400"
                          >
                            {initialsOf(assignee.name)}
                          </div>
                        ) : (
                          <span className="font-mono text-[10px] text-text-muted">
                            {t.id.slice(0, 8)}
                          </span>
                        )}
                      </div>
                      {next && (
                        <button
                          onClick={() =>
                            statusMutation.mutate({ taskId: t.id, status: next })
                          }
                          className="mt-2.5 w-full rounded-md border border-border py-1 text-xs text-text-secondary hover:bg-bg-elevated hover:text-text-primary"
                        >
                          Move to {COLUMNS.find((c) => c.key === next)?.label} →
                        </button>
                      )}
                    </Card>
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

import { useState, FormEvent } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Plus, Bug as BugIcon } from "lucide-react";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import { BugSeverity } from "@/types";
import * as bugsApi from "@/features/bugs/api";
import * as projectsApi from "@/features/projects/api";

const severityTone = { low: "neutral", medium: "brand", high: "warning", critical: "danger" } as const;
const statusTone = {
  open: "danger",
  in_progress: "brand",
  fixed: "info",
  retest: "warning",
  closed: "qa",
} as const;
const SEVERITY_OPTIONS: BugSeverity[] = ["low", "medium", "high", "critical"];

export function BugsPage() {
  const queryClient = useQueryClient();
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [isCreating, setIsCreating] = useState(false);
  const [title, setTitle] = useState("");
  const [environment, setEnvironment] = useState("");
  const [severity, setSeverity] = useState<BugSeverity>("medium");

  const { data: projects } = useQuery({
    queryKey: ["projects"],
    queryFn: projectsApi.listProjects,
  });

  const activeProjectId = selectedProjectId || projects?.[0]?.id || "";

  const { data: bugs, isLoading, isError } = useQuery({
    queryKey: ["bugs", activeProjectId],
    queryFn: () => bugsApi.listBugs(activeProjectId),
    enabled: !!activeProjectId,
  });

  const createMutation = useMutation({
    mutationFn: bugsApi.createBug,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["bugs", activeProjectId] });
      queryClient.invalidateQueries({ queryKey: ["project-health", activeProjectId] });
      setIsCreating(false);
      setTitle("");
      setEnvironment("");
      setSeverity("medium");
    },
  });

  function handleCreate(e: FormEvent) {
    e.preventDefault();
    if (!title.trim() || !activeProjectId) return;
    createMutation.mutate({ title, project_id: activeProjectId, environment, severity });
  }

  if (projects && projects.length === 0) {
    return (
      <EmptyState
        icon={BugIcon}
        title="No projects yet"
        description="Create a project first — bugs live inside a project."
      />
    );
  }

  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-xl font-semibold text-text-primary">Bugs</h2>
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
          <Plus size={15} /> Report bug
        </Button>
      </div>

      {isCreating && (
        <Card className="p-4">
          <form onSubmit={handleCreate} className="space-y-3">
            <input
              autoFocus
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Bug title, e.g. Login button doesn't work on mobile"
              className="w-full rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus:outline-none"
            />
            <input
              value={environment}
              onChange={(e) => setEnvironment(e.target.value)}
              placeholder="Environment, e.g. Android/Chrome"
              className="w-full rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus:outline-none"
            />
            <div>
              <label className="mb-1.5 block text-xs font-medium text-text-secondary">
                Severity
              </label>
              <div className="flex gap-2">
                {SEVERITY_OPTIONS.map((s) => (
                  <button
                    key={s}
                    type="button"
                    onClick={() => setSeverity(s)}
                    className={
                      "rounded-md border px-3 py-1 text-xs font-medium capitalize transition-colors " +
                      (severity === s
                        ? "border-brand-500 bg-brand-500/10 text-brand-400"
                        : "border-border text-text-secondary hover:bg-bg-elevated")
                    }
                  >
                    {s}
                  </button>
                ))}
              </div>
            </div>
            {createMutation.isError && (
              <p className="text-xs text-danger">
                Couldn't report bug. Viewers can't create bugs — check your role.
              </p>
            )}
            <div className="flex gap-2">
              <Button type="submit" size="sm" disabled={createMutation.isPending}>
                Report
              </Button>
              <Button type="button" variant="secondary" size="sm" onClick={() => setIsCreating(false)}>
                Cancel
              </Button>
            </div>
          </form>
        </Card>
      )}

      {isLoading && <p className="text-sm text-text-muted">Loading bugs…</p>}
      {isError && <p className="text-sm text-danger">Couldn't load bugs.</p>}

      {bugs && bugs.length === 0 && (
        <EmptyState
          icon={BugIcon}
          title="No bugs reported"
          description="This project is bug-free — or nobody's found one yet."
        />
      )}

      {bugs && bugs.length > 0 && (
        <Card className="overflow-hidden">
          <table className="w-full text-left text-sm">
            <thead>
              <tr className="border-b border-border text-xs uppercase tracking-wide text-text-muted">
                <th className="px-4 py-3 font-medium">Bug</th>
                <th className="px-4 py-3 font-medium">Severity</th>
                <th className="px-4 py-3 font-medium">Priority</th>
                <th className="px-4 py-3 font-medium">Status</th>
                <th className="px-4 py-3 font-medium">Environment</th>
              </tr>
            </thead>
            <tbody>
              {bugs.map((b) => (
                <tr key={b.id} className="border-b border-border last:border-0 hover:bg-bg-elevated/40">
                  <td className="px-4 py-3">
                    <p className="font-medium text-text-primary">{b.title}</p>
                    <p className="font-mono text-xs text-text-muted">{b.id.slice(0, 8)}</p>
                  </td>
                  <td className="px-4 py-3"><Badge tone={severityTone[b.severity]}>{b.severity}</Badge></td>
                  <td className="px-4 py-3"><span className="font-mono text-xs text-text-secondary">{b.priority}</span></td>
                  <td className="px-4 py-3"><Badge tone={statusTone[b.status]}>{b.status.replace("_", " ")}</Badge></td>
                  <td className="px-4 py-3 text-text-secondary">{b.environment || "—"}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </Card>
      )}
    </div>
  );
}

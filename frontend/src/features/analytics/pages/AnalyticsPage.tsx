import { useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { Card, CardHeader, CardContent } from "@/components/ui/Card";
import { EmptyState } from "@/components/ui/EmptyState";
import { BarChart3 } from "lucide-react";
import * as analyticsApi from "@/features/analytics/api";
import * as projectsApi from "@/features/projects/api";

const SEVERITY_ORDER = ["critical", "high", "medium", "low"] as const;
const severityColor: Record<string, string> = {
  critical: "bg-danger",
  high: "bg-warning",
  medium: "bg-brand-500",
  low: "bg-text-muted",
};

const STATUS_LABELS: Record<string, string> = {
  todo: "To Do",
  in_progress: "In Progress",
  review: "Review",
  done: "Done",
};
const STATUS_COLOR: Record<string, string> = {
  todo: "bg-text-muted",
  in_progress: "bg-brand-500",
  review: "bg-warning",
  done: "bg-qa-500",
};

function formatDayLabel(iso: string): string {
  const d = new Date(iso + "T00:00:00");
  return d.toLocaleDateString(undefined, { weekday: "short" });
}

export function AnalyticsPage() {
  const [selectedProjectId, setSelectedProjectId] = useState("");

  const { data: projects } = useQuery({
    queryKey: ["projects"],
    queryFn: projectsApi.listProjects,
  });
  const activeProjectId = selectedProjectId || projects?.[0]?.id || "";

  const { data, isLoading } = useQuery({
    queryKey: ["analytics", activeProjectId],
    queryFn: () => analyticsApi.getProjectAnalytics(activeProjectId),
    enabled: !!activeProjectId,
  });

  if (projects && projects.length === 0) {
    return (
      <EmptyState
        icon={BarChart3}
        title="No projects yet"
        description="Create a project first — analytics are calculated per project."
      />
    );
  }

  const maxDayCount = data
    ? Math.max(1, ...data.tasks_completed_last_7_days.map((d) => d.count))
    : 1;
  const totalOpenBugs = data?.open_bugs_count ?? 0;
  const totalTasks = data
    ? Object.values(data.tasks_by_status).reduce((a, b) => a + b, 0)
    : 0;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-xl font-semibold text-text-primary">Analytics</h2>
          <p className="mt-1 text-sm text-text-secondary">
            Project health, velocity and testing trends
          </p>
        </div>
        <select
          value={activeProjectId}
          onChange={(e) => setSelectedProjectId(e.target.value)}
          className="rounded-md border border-border bg-bg-elevated px-2 py-1 text-sm text-text-secondary focus:outline-none"
        >
          {projects?.map((p) => (
            <option key={p.id} value={p.id}>
              {p.name}
            </option>
          ))}
        </select>
      </div>

      {isLoading && <p className="text-sm text-text-muted">Loading analytics…</p>}

      {data && (
        <>
          <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
            <Card className="p-5">
              <p className="text-sm text-text-secondary">Open bugs</p>
              <p className="mt-2 font-display text-2xl font-semibold text-text-primary">
                {totalOpenBugs}
              </p>
            </Card>
            <Card className="p-5">
              <p className="text-sm text-text-secondary">Total tasks</p>
              <p className="mt-2 font-display text-2xl font-semibold text-text-primary">
                {totalTasks}
              </p>
            </Card>
            <Card className="p-5">
              <p className="text-sm text-text-secondary">Test cases</p>
              <p className="mt-2 font-display text-2xl font-semibold text-text-primary">
                {data.total_test_cases}
              </p>
            </Card>
            <Card className="p-5">
              <p className="text-sm text-text-secondary">Test pass rate</p>
              <p className="mt-2 font-display text-2xl font-semibold text-text-primary">
                {data.test_pass_rate !== null ? `${Math.round(data.test_pass_rate * 100)}%` : "—"}
              </p>
            </Card>
          </div>

          <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
            <Card className="lg:col-span-2">
              <CardHeader>
                <h3 className="font-display text-sm font-semibold text-text-primary">
                  Tasks completed — last 7 days
                </h3>
              </CardHeader>
              <CardContent>
                <div className="flex h-40 items-end gap-3">
                  {data.tasks_completed_last_7_days.map((d) => (
                    <div key={d.date} className="flex flex-1 flex-col items-center gap-2">
                      <span className="font-mono text-[10px] text-text-muted">{d.count}</span>
                      <div
                        className="w-full rounded-t-md bg-seam-vertical opacity-90"
                        style={{ height: `${Math.max(4, (d.count / maxDayCount) * 100)}%` }}
                      />
                      <span className="text-[11px] text-text-muted">{formatDayLabel(d.date)}</span>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <h3 className="font-display text-sm font-semibold text-text-primary">
                  Open bugs by severity
                </h3>
              </CardHeader>
              <CardContent className="space-y-3">
                {SEVERITY_ORDER.map((s) => {
                  const value = data.bugs_by_severity[s] ?? 0;
                  const pct = totalOpenBugs > 0 ? (value / totalOpenBugs) * 100 : 0;
                  return (
                    <div key={s} className="flex items-center gap-3">
                      <span className="w-14 text-xs capitalize text-text-secondary">{s}</span>
                      <div className="h-2 flex-1 overflow-hidden rounded-full bg-bg-elevated">
                        <div
                          className={`h-full rounded-full ${severityColor[s]}`}
                          style={{ width: `${pct}%` }}
                        />
                      </div>
                      <span className="w-4 font-mono text-xs text-text-muted">{value}</span>
                    </div>
                  );
                })}
                {totalOpenBugs === 0 && (
                  <p className="text-xs text-text-muted">No open bugs — clean slate.</p>
                )}
              </CardContent>
            </Card>
          </div>

          <Card>
            <CardHeader>
              <h3 className="font-display text-sm font-semibold text-text-primary">
                Tasks by status
              </h3>
            </CardHeader>
            <CardContent className="space-y-3">
              {Object.entries(data.tasks_by_status).map(([status, count]) => {
                const pct = totalTasks > 0 ? (count / totalTasks) * 100 : 0;
                return (
                  <div key={status} className="flex items-center gap-3">
                    <span className="w-24 text-xs text-text-secondary">
                      {STATUS_LABELS[status] ?? status}
                    </span>
                    <div className="h-2 flex-1 overflow-hidden rounded-full bg-bg-elevated">
                      <div
                        className={`h-full rounded-full ${STATUS_COLOR[status]}`}
                        style={{ width: `${pct}%` }}
                      />
                    </div>
                    <span className="w-4 font-mono text-xs text-text-muted">{count}</span>
                  </div>
                );
              })}
              {totalTasks === 0 && (
                <p className="text-xs text-text-muted">No tasks yet in this project.</p>
              )}
            </CardContent>
          </Card>
        </>
      )}
    </div>
  );
}

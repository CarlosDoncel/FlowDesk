import { useQuery, useQueries } from "@tanstack/react-query";
import { SquareCheckBig, Bug, TrendingUp, FlaskConical } from "lucide-react";
import { StatCard } from "@/components/ui/StatCard";
import { Card, CardHeader, CardContent } from "@/components/ui/Card";
import { HealthPill } from "@/components/ui/HealthPill";
import { ActivityFeed } from "@/features/activity/ActivityFeed";
import { useAuth } from "@/features/auth/context/AuthContext";
import * as projectsApi from "@/features/projects/api";
import * as analyticsApi from "@/features/analytics/api";

export function DashboardPage() {
  const { user } = useAuth();
  const { data: projects } = useQuery({
    queryKey: ["projects"],
    queryFn: projectsApi.listProjects,
  });

  // Trae el analytics de cada proyecto en paralelo — de ahí sacamos
  // bugs abiertos, tasks por estado (para el % de progreso real) y
  // tasks completadas los últimos 7 días (para la velocidad).
  const analyticsQueries = useQueries({
    queries: (projects ?? []).map((p) => ({
      queryKey: ["analytics", p.id],
      queryFn: () => analyticsApi.getProjectAnalytics(p.id),
      enabled: !!projects,
    })),
  });

  const analyticsLoaded = analyticsQueries.every((q) => q.data);
  const allAnalytics = analyticsQueries.map((q) => q.data).filter(Boolean);

  const totalOpenBugs = analyticsLoaded
    ? allAnalytics.reduce((sum, a) => sum + (a?.open_bugs_count ?? 0), 0)
    : null;

  const passRates = allAnalytics
    .map((a) => a?.test_pass_rate)
    .filter((r): r is number => r !== null && r !== undefined);
  const avgTestCoverage =
    analyticsLoaded && passRates.length > 0
      ? Math.round((passRates.reduce((s, r) => s + r, 0) / passRates.length) * 100)
      : null;

  const totalCompletedLast7Days = analyticsLoaded
    ? allAnalytics.reduce(
        (sum, a) =>
          sum + (a?.tasks_completed_last_7_days.reduce((s, d) => s + d.count, 0) ?? 0),
        0
      )
    : null;
  const avgVelocityPerDay =
    totalCompletedLast7Days !== null ? (totalCompletedLast7Days / 7).toFixed(1) : null;

  function realProgressFor(projectId: string): number | null {
    const analytics = analyticsQueries.find((q, i) => projects?.[i]?.id === projectId)?.data;
    if (!analytics) return null;
    const byStatus = analytics.tasks_by_status;
    const total = Object.values(byStatus).reduce((a, b) => a + b, 0);
    if (total === 0) return 0;
    return Math.round(((byStatus["done"] ?? 0) / total) * 100);
  }

  const firstName = user?.name?.split(" ")[0] ?? "there";
  const firstProjectId = projects?.[0]?.id;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="font-display text-xl font-semibold text-text-primary">
          Good to see you, {firstName}
        </h2>
        <p className="mt-1 text-sm text-text-secondary">
          Here's what's happening across your projects today.
        </p>
      </div>

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        <StatCard label="Projects" value={projects?.length ?? "—"} icon={SquareCheckBig} tone="brand" />
        <StatCard
          label="Open bugs"
          value={totalOpenBugs ?? "—"}
          icon={Bug}
          tone="danger"
        />
        <StatCard
          label="Test coverage"
          value={avgTestCoverage !== null ? `${avgTestCoverage}%` : "—"}
          icon={FlaskConical}
          tone="qa"
        />
        <StatCard
          label="Avg. velocity"
          value={avgVelocityPerDay !== null ? `${avgVelocityPerDay}/day` : "—"}
          icon={TrendingUp}
          tone="brand"
        />
      </div>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-3">
        <Card className="lg:col-span-2">
          <CardHeader>
            <h3 className="font-display text-sm font-semibold text-text-primary">
              Project progress
            </h3>
          </CardHeader>
          <CardContent className="space-y-4">
            {!projects || projects.length === 0 ? (
              <p className="text-sm text-text-muted">
                No projects yet — create one from the Projects tab.
              </p>
            ) : (
              projects.map((p) => {
                const progress = realProgressFor(p.id);
                return (
                  <div key={p.id}>
                    <div className="mb-1.5 flex items-center justify-between">
                      <span className="text-sm font-medium text-text-primary">{p.name}</span>
                      <div className="flex items-center gap-3">
                        <HealthPill projectId={p.id} />
                        <span className="font-mono text-xs text-text-muted">
                          {progress !== null ? `${progress}%` : "…"}
                        </span>
                      </div>
                    </div>
                    <div className="h-1.5 w-full overflow-hidden rounded-full bg-bg-elevated">
                      <div
                        className="h-full rounded-full bg-seam"
                        style={{ width: `${progress ?? 0}%` }}
                      />
                    </div>
                  </div>
                );
              })
            )}
          </CardContent>
        </Card>

        <Card>
          <CardHeader>
            <h3 className="font-display text-sm font-semibold text-text-primary">
              Activity feed
            </h3>
          </CardHeader>
          <CardContent>
            <ActivityFeed projectId={firstProjectId} />
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

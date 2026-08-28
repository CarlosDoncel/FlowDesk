import { useQuery } from "@tanstack/react-query";
import { SquareCheckBig, Bug, TrendingUp, FlaskConical } from "lucide-react";
import { StatCard } from "@/components/ui/StatCard";
import { Card, CardHeader, CardContent } from "@/components/ui/Card";
import { HealthPill } from "@/components/ui/HealthPill";
import { ActivityFeed } from "@/features/activity/ActivityFeed";
import { useAuth } from "@/features/auth/context/AuthContext";
import * as projectsApi from "@/features/projects/api";

export function DashboardPage() {
  const { user } = useAuth();
  const { data: projects } = useQuery({
    queryKey: ["projects"],
    queryFn: projectsApi.listProjects,
  });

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
        <StatCard label="Open bugs" value="—" icon={Bug} tone="danger" />
        <StatCard label="Test coverage" value="—" icon={FlaskConical} tone="qa" />
        <StatCard label="Avg. velocity" value="—" icon={TrendingUp} tone="brand" />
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
              projects.map((p) => (
                <div key={p.id}>
                  <div className="mb-1.5 flex items-center justify-between">
                    <span className="text-sm font-medium text-text-primary">{p.name}</span>
                    <div className="flex items-center gap-3">
                      <HealthPill projectId={p.id} />
                      <span className="font-mono text-xs text-text-muted">{p.progress}%</span>
                    </div>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-bg-elevated">
                    <div
                      className="h-full rounded-full bg-seam"
                      style={{ width: `${p.progress}%` }}
                    />
                  </div>
                </div>
              ))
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

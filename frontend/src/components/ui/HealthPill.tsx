import { useQuery } from "@tanstack/react-query";
import { cn } from "@/lib/cn";
import * as projectsApi from "@/features/projects/api";

type Health = "healthy" | "at_risk" | "critical";

const config: Record<Health, { label: string; dot: string; text: string }> = {
  healthy: { label: "Healthy", dot: "bg-qa-500", text: "text-qa-500" },
  at_risk: { label: "At Risk", dot: "bg-warning", text: "text-warning" },
  critical: { label: "Critical", dot: "bg-danger", text: "text-danger" },
};

/**
 * Consulta el health real (GET /projects/{id}/health), calculado en el
 * backend a partir de tareas atrasadas y bugs críticos/altos — no es
 * solo el campo `status` estático del proyecto.
 */
export function HealthPill({ projectId }: { projectId: string }) {
  const { data } = useQuery({
    queryKey: ["project-health", projectId],
    queryFn: () => projectsApi.getProjectHealth(projectId),
  });

  if (!data) {
    return <span className="text-xs text-text-muted">…</span>;
  }

  const c = config[data.health];
  const title =
    data.reasons.length > 0
      ? data.reasons.join(", ") + (data.suggested_action ? ` — ${data.suggested_action}` : "")
      : "No issues detected";

  return (
    <span
      title={title}
      className={cn("inline-flex items-center gap-1.5 text-xs font-medium", c.text)}
    >
      <span className={cn("h-1.5 w-1.5 rounded-full", c.dot)} />
      {c.label}
    </span>
  );
}

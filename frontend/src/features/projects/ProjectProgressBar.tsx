import { useQuery } from "@tanstack/react-query";
import * as analyticsApi from "@/features/analytics/api";

/**
 * El campo `progress` del proyecto es un número manual que nadie actualiza
 * automáticamente. Este componente calcula el progreso real a partir de
 * tasks_by_status (tareas "done" / total), usando el mismo endpoint de
 * Analytics que ya existe — sin necesidad de tocar el backend.
 */
export function ProjectProgressBar({ projectId }: { projectId: string }) {
  const { data } = useQuery({
    queryKey: ["analytics", projectId],
    queryFn: () => analyticsApi.getProjectAnalytics(projectId),
  });

  const total = data ? Object.values(data.tasks_by_status).reduce((a, b) => a + b, 0) : 0;
  const progress = data && total > 0 ? Math.round(((data.tasks_by_status["done"] ?? 0) / total) * 100) : 0;

  return (
    <div>
      <div className="mb-1.5 flex items-center justify-between text-xs text-text-muted">
        <span>Progress</span>
        <span className="font-mono">{data ? `${progress}%` : "…"}</span>
      </div>
      <div className="h-1.5 w-full overflow-hidden rounded-full bg-bg-elevated">
        <div className="h-full rounded-full bg-seam" style={{ width: `${progress}%` }} />
      </div>
    </div>
  );
}

import { useQuery } from "@tanstack/react-query";
import { Activity } from "lucide-react";
import * as activityApi from "@/features/activity/api";

function timeAgo(iso: string): string {
  const diffMs = Date.now() - new Date(iso).getTime();
  const minutes = Math.floor(diffMs / 60000);
  if (minutes < 1) return "just now";
  if (minutes < 60) return `${minutes}m ago`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `${hours}h ago`;
  const days = Math.floor(hours / 24);
  return `${days}d ago`;
}

export function ActivityFeed({ projectId }: { projectId?: string }) {
  const { data: events, isLoading } = useQuery({
    queryKey: ["activity", projectId],
    queryFn: () => activityApi.listActivity(projectId!),
    enabled: !!projectId,
  });

  if (!projectId) {
    return <p className="text-sm text-text-muted">Select a project to see its activity.</p>;
  }

  if (isLoading) {
    return <p className="text-sm text-text-muted">Loading activity…</p>;
  }

  if (!events || events.length === 0) {
    return (
      <p className="text-sm text-text-muted">
        No activity yet — actions on tasks and bugs will show up here.
      </p>
    );
  }

  return (
    <div className="space-y-4">
      {events.map((e) => (
        <div key={e.id} className="flex gap-3">
          <div className="flex h-7 w-7 shrink-0 items-center justify-center rounded-full bg-brand-500/15 text-brand-400">
            <Activity size={13} />
          </div>
          <div className="min-w-0">
            <p className="text-sm text-text-primary">{e.action}</p>
            <p className="text-xs text-text-muted">{timeAgo(e.created_at)}</p>
          </div>
        </div>
      ))}
    </div>
  );
}

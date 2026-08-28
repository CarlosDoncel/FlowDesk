import { useState, FormEvent } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Plus } from "lucide-react";
import { Card, CardContent } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { HealthPill } from "@/components/ui/HealthPill";
import { EmptyState } from "@/components/ui/EmptyState";
import { ProjectMembersPanel } from "@/features/projects/ProjectMembersPanel";
import { FolderKanban } from "lucide-react";
import * as projectsApi from "@/features/projects/api";

export function ProjectsPage() {
  const queryClient = useQueryClient();
  const [isCreating, setIsCreating] = useState(false);
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");

  const { data: projects, isLoading, isError } = useQuery({
    queryKey: ["projects"],
    queryFn: projectsApi.listProjects,
  });

  const createMutation = useMutation({
    mutationFn: projectsApi.createProject,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["projects"] });
      setIsCreating(false);
      setName("");
      setDescription("");
    },
  });

  function handleCreate(e: FormEvent) {
    e.preventDefault();
    if (!name.trim()) return;
    createMutation.mutate({ name, description });
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="font-display text-xl font-semibold text-text-primary">Projects</h2>
          <p className="mt-1 text-sm text-text-secondary">
            {projects ? `${projects.length} projects across your workspace` : "Loading…"}
          </p>
        </div>
        <Button size="sm" onClick={() => setIsCreating((v) => !v)}>
          <Plus size={15} /> New project
        </Button>
      </div>

      {isCreating && (
        <Card className="p-5">
          <form onSubmit={handleCreate} className="space-y-3">
            <div>
              <label className="mb-1.5 block text-xs font-medium text-text-secondary">Name</label>
              <input
                autoFocus
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="e.g. Portfolio API"
                className="w-full rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-text-secondary">
                Description
              </label>
              <input
                value={description}
                onChange={(e) => setDescription(e.target.value)}
                placeholder="Optional"
                className="w-full rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus:outline-none"
              />
            </div>
            {createMutation.isError && (
              <p className="text-xs text-danger">
                Couldn't create project. Do you have permission (Admin/Developer)?
              </p>
            )}
            <div className="flex gap-2">
              <Button type="submit" size="sm" disabled={createMutation.isPending}>
                {createMutation.isPending ? "Creating…" : "Create"}
              </Button>
              <Button type="button" variant="secondary" size="sm" onClick={() => setIsCreating(false)}>
                Cancel
              </Button>
            </div>
          </form>
        </Card>
      )}

      {isLoading && <p className="text-sm text-text-muted">Loading projects…</p>}

      {isError && (
        <p className="text-sm text-danger">
          Couldn't load projects. Is the backend running at the expected URL?
        </p>
      )}

      {projects && projects.length === 0 && (
        <EmptyState
          icon={FolderKanban}
          title="No projects yet"
          description="Create your first project to start organizing tasks, bugs and tests."
          actionLabel="New project"
          onAction={() => setIsCreating(true)}
        />
      )}

      {projects && projects.length > 0 && (
        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {projects.map((p) => (
            <Card key={p.id} className="seam-border-top cursor-pointer transition-colors hover:bg-bg-elevated/40">
              <CardContent className="pt-5">
                <div className="flex items-start justify-between">
                  <h3 className="font-display text-base font-semibold text-text-primary">
                    {p.name}
                  </h3>
                  <HealthPill projectId={p.id} />
                </div>
                <p className="mt-1.5 line-clamp-2 text-sm text-text-secondary">
                  {p.description || "No description yet."}
                </p>

                <div className="mt-4">
                  <div className="mb-1.5 flex items-center justify-between text-xs text-text-muted">
                    <span>Progress</span>
                    <span className="font-mono">{p.progress}%</span>
                  </div>
                  <div className="h-1.5 w-full overflow-hidden rounded-full bg-bg-elevated">
                    <div className="h-full rounded-full bg-seam" style={{ width: `${p.progress}%` }} />
                  </div>
                </div>

                <ProjectMembersPanel projectId={p.id} />
              </CardContent>
            </Card>
          ))}
        </div>
      )}
    </div>
  );
}

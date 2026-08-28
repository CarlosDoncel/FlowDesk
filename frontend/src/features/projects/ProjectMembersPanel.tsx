import { useState, FormEvent } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Users, UserPlus } from "lucide-react";
import * as projectsApi from "@/features/projects/api";

export function ProjectMembersPanel({ projectId }: { projectId: string }) {
  const queryClient = useQueryClient();
  const [expanded, setExpanded] = useState(false);
  const [email, setEmail] = useState("");

  const { data: members } = useQuery({
    queryKey: ["project-members", projectId],
    queryFn: () => projectsApi.listMembers(projectId),
    enabled: expanded,
  });

  const inviteMutation = useMutation({
    mutationFn: (email: string) => projectsApi.inviteMember(projectId, email),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["project-members", projectId] });
      setEmail("");
    },
  });

  function handleInvite(e: FormEvent) {
    e.preventDefault();
    if (!email.trim()) return;
    inviteMutation.mutate(email.trim());
  }

  return (
    <div className="mt-4 border-t border-border pt-3" onClick={(e) => e.stopPropagation()}>
      <button
        onClick={() => setExpanded((v) => !v)}
        className="flex items-center gap-1.5 text-xs text-text-secondary hover:text-text-primary"
      >
        <Users size={13} />
        {expanded ? "Hide members" : "Manage members"}
      </button>

      {expanded && (
        <div className="mt-3 space-y-2">
          {members?.map((m) => (
            <div key={m.id} className="flex items-center justify-between text-xs">
              <span className="text-text-primary">{m.name}</span>
              <span className="capitalize text-text-muted">{m.role_in_project}</span>
            </div>
          ))}
          {!members && <p className="text-xs text-text-muted">Loading…</p>}

          <form onSubmit={handleInvite} className="flex gap-1.5 pt-1">
            <input
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="teammate@email.com"
              className="flex-1 rounded-md border border-border bg-bg-elevated px-2 py-1 text-xs text-text-primary placeholder:text-text-muted focus:outline-none"
            />
            <button
              type="submit"
              disabled={inviteMutation.isPending}
              className="rounded-md bg-brand-500 px-2 py-1 text-white hover:bg-brand-600"
              title="Invite"
            >
              <UserPlus size={13} />
            </button>
          </form>
          {inviteMutation.isError && (
            <p className="text-xs text-danger">
              Couldn't invite — make sure they already have a FlowDesk account.
            </p>
          )}
        </div>
      )}
    </div>
  );
}

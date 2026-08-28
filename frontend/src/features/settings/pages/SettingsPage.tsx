import { useState, FormEvent, useEffect } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Card, CardHeader, CardContent } from "@/components/ui/Card";
import { Button } from "@/components/ui/Button";
import { Badge } from "@/components/ui/Badge";
import { useAuth } from "@/features/auth/context/AuthContext";
import * as authApi from "@/features/auth/api";
import * as usersApi from "@/features/users/api";
import { UserRole } from "@/types";

const ROLE_OPTIONS: UserRole[] = ["admin", "developer", "qa", "viewer"];

export function SettingsPage() {
  const { user, refreshUser } = useAuth();
  const [name, setName] = useState(user?.name ?? "");
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    if (user?.name) setName(user.name);
  }, [user?.name]);

  const updateNameMutation = useMutation({
    mutationFn: authApi.updateMe,
    onSuccess: async () => {
      await refreshUser();
      setSaved(true);
      setTimeout(() => setSaved(false), 2000);
    },
  });

  function handleSave(e: FormEvent) {
    e.preventDefault();
    if (!name.trim()) return;
    updateNameMutation.mutate(name.trim());
  }

  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h2 className="font-display text-xl font-semibold text-text-primary">Settings</h2>
        <p className="mt-1 text-sm text-text-secondary">Manage your account and preferences</p>
      </div>

      <Card>
        <CardHeader>
          <h3 className="font-display text-sm font-semibold text-text-primary">Profile</h3>
        </CardHeader>
        <CardContent>
          <form onSubmit={handleSave} className="space-y-4">
            <div>
              <label className="mb-1.5 block text-xs font-medium text-text-secondary">Name</label>
              <input
                value={name}
                onChange={(e) => setName(e.target.value)}
                className="w-full rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-primary focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-text-secondary">Email</label>
              <input
                disabled
                value={user?.email ?? ""}
                className="w-full rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-muted"
              />
              <p className="mt-1 text-xs text-text-muted">Email can't be changed yet.</p>
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-text-secondary">Role</label>
              <input
                disabled
                value={user?.role ?? ""}
                className="w-full rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm capitalize text-text-muted"
              />
              <p className="mt-1 text-xs text-text-muted">
                Only an Admin can change your role — ask a project admin.
              </p>
            </div>
            <div className="flex items-center gap-3">
              <Button type="submit" size="sm" disabled={updateNameMutation.isPending}>
                {updateNameMutation.isPending ? "Saving…" : "Save changes"}
              </Button>
              {saved && <span className="text-xs text-qa-500">Saved ✓</span>}
              {updateNameMutation.isError && (
                <span className="text-xs text-danger">Couldn't save. Try again.</span>
              )}
            </div>
          </form>
        </CardContent>
      </Card>

      {user?.role === "admin" && <TeamRolesCard />}
    </div>
  );
}

function TeamRolesCard() {
  const queryClient = useQueryClient();
  const { user: me } = useAuth();

  const { data: users, isLoading } = useQuery({
    queryKey: ["users"],
    queryFn: usersApi.listUsers,
  });

  const roleMutation = useMutation({
    mutationFn: ({ userId, role }: { userId: string; role: UserRole }) =>
      usersApi.updateUserRole(userId, role),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["users"] });
    },
  });

  return (
    <Card>
      <CardHeader>
        <h3 className="font-display text-sm font-semibold text-text-primary">Team</h3>
        <Badge tone="brand">Admin only</Badge>
      </CardHeader>
      <CardContent className="space-y-2">
        {isLoading && <p className="text-sm text-text-muted">Loading team…</p>}
        {users?.map((u) => (
          <div
            key={u.id}
            className="flex items-center justify-between rounded-lg border border-border px-3 py-2.5"
          >
            <div>
              <p className="text-sm font-medium text-text-primary">{u.name}</p>
              <p className="text-xs text-text-muted">{u.email}</p>
            </div>
            {u.id === me?.id ? (
              <span className="text-xs capitalize text-text-muted">{u.role} (you)</span>
            ) : (
              <select
                value={u.role}
                onChange={(e) =>
                  roleMutation.mutate({ userId: u.id, role: e.target.value as UserRole })
                }
                className="rounded-md border border-border bg-bg-elevated px-2 py-1 text-xs capitalize text-text-secondary focus:outline-none"
              >
                {ROLE_OPTIONS.map((r) => (
                  <option key={r} value={r}>
                    {r}
                  </option>
                ))}
              </select>
            )}
          </div>
        ))}
      </CardContent>
    </Card>
  );
}

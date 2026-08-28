import { apiFetch } from "@/lib/api-client";
import { User, UserRole } from "@/types";

export function listUsers() {
  return apiFetch<User[]>("/users");
}

export function updateUserRole(userId: string, role: UserRole) {
  return apiFetch<User>(`/users/${userId}/role`, { method: "PATCH", body: { role } });
}

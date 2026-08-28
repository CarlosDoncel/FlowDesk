import { apiFetch } from "@/lib/api-client";

export interface NotificationItem {
  id: string;
  type: string;
  message: string;
  is_read: boolean;
  related_entity_type: string | null;
  related_entity_id: string | null;
  created_at: string;
}

export function listNotifications() {
  return apiFetch<NotificationItem[]>("/notifications");
}

export function getUnreadCount() {
  return apiFetch<{ count: number }>("/notifications/unread-count");
}

export function markAsRead(id: string) {
  return apiFetch<NotificationItem>(`/notifications/${id}/read`, { method: "PATCH" });
}

export function markAllAsRead() {
  return apiFetch<{ updated: number }>("/notifications/read-all", { method: "PATCH" });
}

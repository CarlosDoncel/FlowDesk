import { apiFetch } from "@/lib/api-client";
import { User } from "@/types";

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export function login(email: string, password: string) {
  return apiFetch<TokenResponse>("/auth/login", {
    method: "POST",
    body: { email, password },
    auth: false,
  });
}

export function register(email: string, password: string, name: string) {
  return apiFetch<User>("/auth/register", {
    method: "POST",
    body: { email, password, name },
    auth: false,
  });
}

export function getMe() {
  return apiFetch<User>("/users/me");
}

export function updateMe(name: string) {
  return apiFetch<User>("/users/me", { method: "PATCH", body: { name } });
}

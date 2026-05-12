// Fix useCurrentUser to use proper imports (avoid dynamic require in ESM)
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { useMemo } from "react";

interface JwtPayload {
  sub: string;
  exp: number;
  email?: string;
  role?: string;
}

export interface AuthUser {
  id: string;
  email: string;
  role: "admin" | "manager" | "employee";
}

function decodeJwt(token: string): JwtPayload | null {
  try {
    const [, payload] = token.split(".");
    return JSON.parse(atob(payload.replace(/-/g, "+").replace(/_/g, "/")));
  } catch {
    return null;
  }
}

export function useAuth(): AuthUser | null {
  return useMemo(() => {
    const token = localStorage.getItem("synapwork_token");
    if (!token) return null;
    const payload = decodeJwt(token);
    if (!payload) return null;
    if (Date.now() / 1000 > payload.exp) {
      localStorage.removeItem("synapwork_token");
      return null;
    }
    return {
      id: payload.sub,
      email: payload.email ?? payload.sub,
      role: (payload.role as AuthUser["role"]) ?? "employee",
    };
  }, []);
}

export interface MeResponse {
  id: string;
  email: string;
  full_name: string | null;
  role: string;
  department: string | null;
  job_title: string | null;
}

export function useCurrentUser() {
  return useQuery({
    queryKey: ["me"],
    queryFn: () => api.get<MeResponse>("/api/v1/auth/me"),
    staleTime: 1000 * 60 * 10,
    retry: false,
  });
}

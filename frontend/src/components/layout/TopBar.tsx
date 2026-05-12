import { Moon, Radio, Sun } from "lucide-react";
import { useState } from "react";
import { useCurrentUser } from "@/hooks/useAuth";
import { useRouterState } from "@tanstack/react-router";
import { useOperationalState } from "@/hooks/useOperationalState";

const ROUTE_LABELS: Record<string, { title: string; subtitle: string }> = {
  "/dashboard": { title: "Operations Overview", subtitle: "Onboarding readiness, merit, fit, and exceptions" },
  "/onboarding": { title: "Onboarding Intelligence", subtitle: "Guided ramp-up and company knowledge" },
  "/documents": { title: "My Documents", subtitle: "Project documents, onboarding status, and HR requests" },
  "/workflows": { title: "Project Workflows", subtitle: "Project-linked tasks, blockers, and HR review context" },
  "/evaluations": { title: "Evaluation Intelligence", subtitle: "Explainable scoring and bias-aware review" },
  "/recommendation": { title: "Project Decisioning", subtitle: "Fit, context, and allocation reasoning" },
  "/analytics": { title: "Operational Analytics", subtitle: "Aggregated workforce telemetry only" },
  "/admin/verification": { title: "HR Verification Queue", subtitle: "Escalated cases only" },
  "/admin/users": { title: "User Administration", subtitle: "Access and workforce profile management" },
  "/profile/settings": { title: "Settings", subtitle: "Workspace and user preferences" },
};

export function TopBar() {
  const [dark, setDark] = useState(() => document.documentElement.classList.contains("dark"));
  const { data: me } = useCurrentUser();
  const { data: operationalState } = useOperationalState();
  const { location } = useRouterState();

  const baseRouteMeta = Object.entries(ROUTE_LABELS).find(([key]) => location.pathname.startsWith(key))?.[1] ?? {
    title: "SynapWork AI",
    subtitle: "Operational workforce intelligence",
  };
  const isEmployee = me?.role === "employee";
  const routeMeta = location.pathname.startsWith("/documents") && isEmployee
    ? { title: "Project Documents", subtitle: "Project scope, role guide, and handoff notes" }
    : location.pathname.startsWith("/workflows") && isEmployee
      ? { title: "My Workflows", subtitle: "Assigned project tasks, blockers, and progress" }
      : baseRouteMeta;
  const initials = me?.full_name?.split(" ").map((name) => name[0]).slice(0, 2).join("") ?? "?";
  const systemTone =
    operationalState?.state === "failed"
      ? "text-red-700"
      : operationalState?.state === "degraded"
        ? "text-amber-700"
        : "text-emerald-700";
  const systemLabel =
    operationalState?.state === "failed"
      ? "Service failed"
      : operationalState?.state === "degraded"
        ? "Service degraded"
        : "Operational";

  function toggleTheme() {
    const isDark = !dark;
    setDark(isDark);
    document.documentElement.classList.toggle("dark", isDark);
    localStorage.setItem("synapwork_theme", isDark ? "dark" : "light");
  }

  return (
    <header className="sticky top-0 z-30 border-b border-border bg-background/92 backdrop-blur-sm">
      <div className="flex h-[var(--topbar-height)] items-center justify-between px-6">
        <div className="min-w-0">
          <div className="flex items-center gap-3">
            <h1 className="truncate text-sm font-semibold text-foreground">{routeMeta.title}</h1>
            <span className={`inline-flex items-center gap-1 text-[11px] font-medium ${systemTone}`}>
              <Radio className="h-3 w-3" />
              {systemLabel}
            </span>
          </div>
          <p className="mt-0.5 truncate text-xs text-muted-foreground">{routeMeta.subtitle}</p>
        </div>

        <div className="flex items-center gap-2">
          <button
            onClick={toggleTheme}
            className="flex h-9 w-9 items-center justify-center rounded-[3px] border border-border bg-card/70 text-muted-foreground transition-colors hover:bg-accent hover:text-foreground"
            aria-label="Toggle theme"
          >
            {dark ? <Sun className="h-4 w-4" /> : <Moon className="h-4 w-4" />}
          </button>
          <div
            className="flex h-9 min-w-9 items-center justify-center rounded-[3px] border border-border bg-card px-3 font-mono text-xs font-semibold text-foreground shadow-sm"
            title={me?.full_name ?? "User"}
          >
            {initials}
          </div>
        </div>
      </div>
    </header>
  );
}

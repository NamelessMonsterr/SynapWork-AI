import type { CSSProperties, ComponentType, ReactNode } from "react";
import { Link, useLocation } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import {
  BarChart3,
  Brain,
  FileCheck,
  GitBranch,
  LayoutDashboard,
  LogOut,
  Scale,
  Shield,
  ShieldCheck,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { useAuth, useCurrentUser, type AuthUser } from "@/hooks/useAuth";
import { api } from "@/lib/api";

interface NavItem {
  label: string;
  to: string;
  icon: ComponentType<{ className?: string; style?: CSSProperties }>;
  color: string;
  roles?: ("admin" | "manager" | "employee")[];
  badge?: string;
}

const NAV_ITEMS: NavItem[] = [
  { label: "Dashboard", to: "/dashboard", icon: LayoutDashboard, color: "#b7791f" },
  { label: "Onboarding", to: "/onboarding", icon: Brain, color: "#b7791f", roles: ["admin", "manager"] },
  { label: "My Documents", to: "/documents", icon: FileCheck, color: "#14b8a6" },
  { label: "Workflows", to: "/workflows", icon: GitBranch, color: "#475569" },
  { label: "Evaluations", to: "/evaluations", icon: Scale, color: "#22c55e", roles: ["admin", "manager"] },
  { label: "Project Fit", to: "/recommendation", icon: ShieldCheck, color: "#f59e0b" },
  { label: "Analytics", to: "/analytics", icon: BarChart3, color: "#14b8a6", roles: ["admin", "manager"] },
];

const ADMIN_ITEMS: NavItem[] = [
  { label: "Verification Queue", to: "/admin/verification", icon: ShieldCheck, color: "#ef4444", roles: ["admin", "manager"] },
];

function NavLink({ item }: { item: NavItem }) {
  const { pathname } = useLocation();
  const isActive = pathname.startsWith(item.to);

  return (
    <Link
      to={item.to}
      className={cn(
        "group relative flex items-center gap-3 rounded-[3px] border px-3 py-2 text-sm transition-colors duration-150",
        isActive
          ? "border-primary/30 bg-card text-foreground shadow-sm"
          : "border-transparent text-muted-foreground hover:border-border hover:bg-card/70 hover:text-foreground",
      )}
    >
      <span
        className={cn(
          "absolute left-0 top-0 bottom-0 w-[2px] rounded-r-sm transition-opacity",
          isActive ? "opacity-100" : "opacity-0 group-hover:opacity-50",
        )}
        style={{ backgroundColor: item.color }}
      />
      <item.icon className="h-4 w-4 flex-shrink-0" style={{ color: isActive ? item.color : undefined }} />
      <span className="truncate">{item.label}</span>
      {item.badge && (
        <span className="ml-auto rounded-[3px] border border-border bg-secondary px-1.5 py-0.5 font-mono text-[10px] font-semibold text-muted-foreground">
          {item.badge}
        </span>
      )}
    </Link>
  );
}

function SectionLabel({ children }: { children: ReactNode }) {
  return (
    <p className="mb-2 mt-5 px-1 font-mono text-[10px] font-semibold uppercase tracking-[0.16em] text-muted-foreground/60">
      {children}
    </p>
  );
}

export function AppSidebar() {
  const auth = useAuth();
  const { data: me } = useCurrentUser();
  const effectiveRole = (me?.role as AuthUser["role"] | undefined) ?? auth?.role;
  const effectiveEmail = me?.email ?? auth?.email;
  const isHrRole = effectiveRole === "admin" || effectiveRole === "manager";

  const { data: docs } = useQuery({
    queryKey: ["sidebar-docs"],
    queryFn: () => api.get<{ data: Array<{ status: string }>; count: number }>("/api/v1/documents/all"),
    enabled: !!auth && isHrRole,
  });
  const { data: workflows } = useQuery({
    queryKey: ["sidebar-workflows"],
    queryFn: () => api.get<{ data: unknown[]; count: number }>("/api/v1/workflows/"),
    enabled: !!auth,
  });
  const { data: evals } = useQuery({
    queryKey: ["sidebar-evals"],
    queryFn: () => api.get<{ data: unknown[]; count: number }>("/api/v1/evaluations/my"),
    enabled: !!auth && effectiveRole === "employee",
  });

  function handleLogout() {
    localStorage.removeItem("synapwork_token");
    window.location.href = "/login";
  }

  const flaggedDocs = (docs?.data ?? []).filter((doc) => doc.status === "flagged" || doc.status === "rejected").length;

  const visibleNav = NAV_ITEMS
    .filter((item) => !item.roles || (!!effectiveRole && item.roles.includes(effectiveRole)))
    .map((item) => {
      if (item.to === "/documents") {
        const label = isHrRole ? "Documents" : "Project Docs";
        if (isHrRole && flaggedDocs > 0) return { ...item, label, badge: `${flaggedDocs} flagged` };
        return { ...item, label };
      }
      if (item.to === "/workflows" && workflows?.count) return { ...item, badge: String(workflows.count) };
      if (item.to === "/evaluations" && evals?.count) return { ...item, badge: String(evals.count) };
      return item;
    });

  const visibleAdmin = ADMIN_ITEMS.filter((item) => !item.roles || (!!effectiveRole && item.roles.includes(effectiveRole)));
  const initials = effectiveEmail?.slice(0, 2).toUpperCase() ?? "SW";

  return (
    <aside className="sidebar">
      <div className="border-b border-[hsl(var(--sidebar-border))] px-4 py-4">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-[3px] border border-primary/30 bg-primary font-mono text-[11px] font-bold text-primary-foreground">
            SW
          </div>
          <div className="min-w-0">
            <p className="truncate text-sm font-semibold text-foreground">SynapWork AI</p>
            <p className="truncate text-[11px] text-muted-foreground">Workforce intelligence</p>
          </div>
        </div>
      </div>

      <nav className="flex-1 overflow-y-auto px-3 py-4">
        <SectionLabel>Operations</SectionLabel>
        <div className="space-y-1">
          {visibleNav.map((item) => <NavLink key={item.to} item={item} />)}
        </div>

        {visibleAdmin.length > 0 && (
          <>
            <SectionLabel>Administration</SectionLabel>
            <div className="space-y-1">
              {visibleAdmin.map((item) => <NavLink key={item.to} item={item} />)}
            </div>
          </>
        )}
      </nav>

      <div className="border-t border-[hsl(var(--sidebar-border))] px-4 py-3">
        <div className="rounded-[3px] border border-border bg-card/70 p-3 shadow-sm">
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-[3px] border border-border bg-secondary font-mono text-xs font-semibold text-foreground">
              {initials}
            </div>
            <div className="min-w-0">
              <p className="truncate text-xs font-semibold text-foreground">{effectiveEmail?.split("@")[0] ?? "workspace"}</p>
              <p className="text-[11px] capitalize text-muted-foreground">{effectiveRole ?? "user"}</p>
            </div>
          </div>
          <button
            onClick={handleLogout}
            className="mt-3 flex w-full items-center gap-2 rounded-[3px] border border-border px-3 py-2 text-xs text-muted-foreground transition-colors hover:border-red-500/20 hover:bg-red-500/10 hover:text-red-700"
          >
            <LogOut className="h-3.5 w-3.5" />
            Sign out
          </button>
        </div>
      </div>

      <div className="border-t border-[hsl(var(--sidebar-border))] px-4 py-3">
        <div className="flex items-center gap-2">
          <Shield className="h-3.5 w-3.5 text-emerald-400" />
          <span className="text-[10px] font-medium uppercase tracking-[0.16em] text-muted-foreground">Privacy-first platform</span>
        </div>
      </div>
    </aside>
  );
}

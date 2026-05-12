import { useEffect, type ReactNode } from "react";
import { useNavigate } from "@tanstack/react-router";
import { ShieldAlert } from "lucide-react";
import { useCurrentUser, type AuthUser } from "@/hooks/useAuth";

interface RoleGateProps {
  allowed: AuthUser["role"][];
  children: ReactNode;
}

export function RoleGate({ allowed, children }: RoleGateProps) {
  const navigate = useNavigate();
  const { data: me, isLoading } = useCurrentUser();
  const role = me?.role as AuthUser["role"] | undefined;
  const permitted = !!role && allowed.includes(role);

  useEffect(() => {
    if (isLoading || permitted) return;
    void navigate({ to: "/dashboard", replace: true });
  }, [isLoading, navigate, permitted]);

  if (isLoading) {
    return <div className="h-48 rounded-sm border border-border bg-secondary/40 skeleton" />;
  }

  if (!permitted) {
    return (
      <div className="glass-card max-w-2xl p-6">
        <div className="flex items-start gap-3">
          <div className="rounded-sm border border-amber-500/20 bg-amber-500/10 p-2 text-amber-300">
            <ShieldAlert className="h-5 w-5" />
          </div>
          <div>
            <h1 className="text-base font-semibold text-foreground">Restricted HR workspace</h1>
            <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
              This area is limited to HR and managers. Employees can access documents, workflows, dashboard summaries, and project fit without receiving HR review privileges.
            </p>
          </div>
        </div>
      </div>
    );
  }

  return <>{children}</>;
}

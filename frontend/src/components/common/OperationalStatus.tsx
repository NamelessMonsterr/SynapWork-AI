import { AlertTriangle, Info, ServerCrash } from "lucide-react";

import type { ClientOperationalState } from "@/lib/operational";

function StatusIcon({ state }: { state: ClientOperationalState["state"] }) {
  if (state === "failed") return <ServerCrash className="h-4 w-4 text-red-400" />;
  if (state === "degraded") return <AlertTriangle className="h-4 w-4 text-amber-400" />;
  return <Info className="h-4 w-4 text-emerald-400" />;
}

export function OperationalBanner({
  state,
  refreshPending = false,
}: {
  state: ClientOperationalState;
  refreshPending?: boolean;
}) {
  if (state.state !== "degraded") return null;

  return (
    <div className="mb-4 rounded-md border border-amber-500/30 bg-amber-500/10 px-4 py-3">
      <div className="flex items-start gap-3">
        <StatusIcon state={state.state} />
        <div className="space-y-1">
          <p className="text-sm font-semibold text-amber-300">{state.title}</p>
          <p className="text-xs text-amber-100/90">{state.message}</p>
          {state.impact && <p className="text-xs text-amber-200/80">Impact: {state.impact}</p>}
          {state.remediation && (
            <p className="text-xs text-amber-200/80">Remediation: {state.remediation}</p>
          )}
          {refreshPending && (
            <p className="text-xs text-amber-200/80">
              Revalidating feature data so cached content does not outrank current platform state.
            </p>
          )}
        </div>
      </div>
    </div>
  );
}

export function OperationalFailureScreen({ state }: { state: ClientOperationalState }) {
  return (
    <div className="mx-auto mt-12 max-w-3xl rounded-md border border-red-500/30 bg-red-500/10 p-8">
      <div className="flex items-start gap-4">
        <StatusIcon state={state.state} />
        <div className="space-y-2">
          <p className="text-lg font-semibold text-red-200">{state.title}</p>
          <p className="text-sm text-red-100/90">{state.message}</p>
          {state.category && (
            <p className="text-xs uppercase tracking-wide text-red-300/90">
              Category: {state.category}
            </p>
          )}
          {state.impact && <p className="text-sm text-red-100/80">Impact: {state.impact}</p>}
          {state.remediation && (
            <p className="text-sm text-red-100/80">Remediation: {state.remediation}</p>
          )}
          <div className="pt-2 text-xs text-red-200/70">
            Environment: {state.environment} · Demo mode: {String(state.demoMode)}
          </div>
        </div>
      </div>
    </div>
  );
}

export function OperationalLoadingScreen() {
  return (
    <div className="mx-auto mt-12 max-w-3xl rounded-md border border-border bg-card p-8">
      <div className="space-y-2">
        <p className="text-lg font-semibold text-foreground">Checking platform state</p>
        <p className="text-sm text-muted-foreground">
          Validating backend readiness before rendering the authenticated workspace.
        </p>
      </div>
    </div>
  );
}

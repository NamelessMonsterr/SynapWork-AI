/**
 * routes/_layout.tsx — authenticated shell with AnimatePresence page transitions
 */

import { useEffect, useRef, useState } from "react";
import { useIsFetching, useQueryClient } from "@tanstack/react-query";
import { createFileRoute, Outlet, redirect } from "@tanstack/react-router";
import {
  OperationalBanner,
  OperationalFailureScreen,
  OperationalLoadingScreen,
} from "@/components/common/OperationalStatus";
import { AppSidebar } from "@/components/layout/AppSidebar";
import { TopBar } from "@/components/layout/TopBar";
import { PageWrapper } from "@/components/common/PageWrapper";
import { useOperationalState } from "@/hooks/useOperationalState";
import {
  advanceOperationalEpoch,
  classifyOperationalTransition,
  getOperationalEpoch,
  isOperationalQueryKey,
  type SystemState,
} from "@/lib/operational";

export const Route = createFileRoute("/_layout")({
  beforeLoad: () => {
    const token = localStorage.getItem("synapwork_token");
    if (!token) throw redirect({ to: "/login" });

    // Quick expiry check — decode without verifying signature
    try {
      const [, payload] = token.split(".");
      const { exp } = JSON.parse(atob(payload.replace(/-/g, "+").replace(/_/g, "/")));
      if (Date.now() / 1000 > exp) {
        localStorage.removeItem("synapwork_token");
        throw redirect({ to: "/login" });
      }
    } catch {
      localStorage.removeItem("synapwork_token");
      throw redirect({ to: "/login" });
    }
  },
  component: AuthLayout,
});

function AuthLayout() {
  const queryClient = useQueryClient();
  const { data: operationalState, isLoading: operationalLoading } = useOperationalState();
  const [refreshPending, setRefreshPending] = useState(false);
  const previousStateRef = useRef<SystemState | null>(null);
  const nonOperationalFetchCount = useIsFetching({
    predicate: (query) => !isOperationalQueryKey(query.queryKey),
  });

  const isFailed = operationalState?.state === "failed";

  useEffect(() => {
    if (!operationalState) return;

    const previousState = previousStateRef.current;
    previousStateRef.current = operationalState.state;
    const transition = classifyOperationalTransition(previousState, operationalState.state);
    const epoch =
      previousState && previousState !== operationalState.state
        ? advanceOperationalEpoch()
        : getOperationalEpoch();

    console.info("[operational-transition]", {
      timestamp: new Date().toISOString(),
      epoch,
      previousState: transition.previousState,
      nextState: transition.nextState,
      nonOperationalFetchCount,
      downgraded: transition.downgraded,
      recovered: transition.recovered,
    });

    if (transition.recovered) {
      setRefreshPending(false);
      void queryClient.invalidateQueries({
        predicate: (query) => !isOperationalQueryKey(query.queryKey),
        refetchType: "active",
      });
      return;
    }

    if (!transition.downgraded) {
      if (operationalState.state === "ready") {
        setRefreshPending(false);
      }
      return;
    }

    setRefreshPending(transition.refreshPending);
    void queryClient.cancelQueries({
      predicate: (query) => !isOperationalQueryKey(query.queryKey),
    });
    void queryClient.resetQueries({
      predicate: (query) => !isOperationalQueryKey(query.queryKey),
    });
  }, [operationalState, queryClient]);

  useEffect(() => {
    if (!refreshPending || nonOperationalFetchCount > 0) return;
    setRefreshPending(false);
  }, [nonOperationalFetchCount, refreshPending]);

  useEffect(() => {
    if (operationalLoading) return;

    const visibleState = isFailed
      ? "failed"
      : operationalState?.state === "degraded"
        ? "degraded"
        : "ready";

    console.info("[operational-render]", {
      timestamp: new Date().toISOString(),
      epoch: getOperationalEpoch(),
      visibleState,
      refreshPending,
      nonOperationalFetchCount,
      visible: true,
    });
  }, [isFailed, nonOperationalFetchCount, operationalLoading, operationalState, refreshPending]);

  return (
    <div className="min-h-screen bg-background">
      <AppSidebar />
      <div className="page-shell">
        <TopBar />
        <main className="relative flex-1 px-6 py-6 w-full">
          <div className="pointer-events-none absolute inset-x-0 top-0 h-px bg-gradient-to-r from-transparent via-primary/30 to-transparent" />
          {operationalLoading ? (
            <OperationalLoadingScreen />
          ) : operationalState?.state === "degraded" && (
            <OperationalBanner state={operationalState} refreshPending={refreshPending} />
          )}
          {!operationalLoading && isFailed ? (
            <OperationalFailureScreen state={operationalState} />
          ) : !operationalLoading ? (
            <PageWrapper>
              <Outlet />
            </PageWrapper>
          ) : null}
        </main>
      </div>
    </div>
  );
}

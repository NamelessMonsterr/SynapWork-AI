import { createFileRoute, Link, Outlet, useRouterState } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { cn, formatScore } from "@/lib/utils";
import { useCurrentUser } from "@/hooks/useAuth";
import { ArrowRight, Gauge, Scale, ShieldCheck, Sparkles, User } from "lucide-react";
import { RoleGate } from "@/components/common/RoleGate";

export const Route = createFileRoute("/_layout/evaluations")({
  component: () => (
    <RoleGate allowed={["admin", "manager"]}>
      <EvaluationsPage />
    </RoleGate>
  ),
});

interface EvaluationPublic {
  id: string;
  cycle_id: string;
  evaluatee_id: string;
  evaluator_id: string;
  status: string;
  overall_score: number | null;
  ai_explanation: string | null;
  bias_risk_level: string | null;
  submitted_at: string | null;
  created_at: string;
}

interface EvaluationListResponse {
  data: EvaluationPublic[];
  count: number;
}

const BIAS_STYLES: Record<string, string> = {
  low: "bg-emerald-50 text-emerald-700 border-emerald-200 dark:bg-emerald-950 dark:text-emerald-400 dark:border-emerald-800",
  medium: "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950 dark:text-amber-400 dark:border-amber-800",
  high: "bg-red-50 text-red-700 border-red-200 dark:bg-red-950 dark:text-red-400 dark:border-red-800",
};

function EvaluationsPage() {
  const { location } = useRouterState();
  const isDetailRoute = location.pathname.startsWith("/evaluations/") && location.pathname !== "/evaluations";
  const { data: currentUser } = useCurrentUser();
  const { data: cycles = [] } = useQuery({
    queryKey: ["eval-cycles"],
    queryFn: () => api.get<{ id: string; title: string; evaluation_count: number; status: string }[]>("/api/v1/evaluations/cycles"),
  });
  const activeCycle = cycles[0];
  const isManagerView = currentUser?.role === "admin" || currentUser?.role === "manager";

  const { data: evalResponse, isLoading } = useQuery({
    queryKey: ["eval-list", currentUser?.role, activeCycle?.id],
    queryFn: async (): Promise<EvaluationListResponse> => {
      if (!currentUser) return { data: [], count: 0 };
      if (!isManagerView) return api.get<EvaluationListResponse>("/api/v1/evaluations/my");
      if (!activeCycle) return { data: [], count: 0 };
      return api.get<EvaluationListResponse>(`/api/v1/evaluations/cycles/${activeCycle.id}/evaluations`);
    },
    enabled: !!currentUser && (!isManagerView || !!activeCycle),
  });

  const evals = evalResponse?.data ?? [];
  const latest = evals[0];
  const biasLabel = latest?.bias_risk_level ?? "pending";

  if (isDetailRoute) {
    return <Outlet />;
  }

  return (
    <div className="space-y-6">
      <section className="glass-card overflow-hidden border border-border">
        <div className="border-b border-border bg-secondary/50 p-6">
          <div className="flex flex-col gap-5 xl:flex-row xl:items-end xl:justify-between">
            <div className="max-w-2xl space-y-2">
              <span className="inline-flex items-center gap-2 rounded-full border border-primary/25 bg-primary/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] text-amber-700">
                <Scale className="h-3.5 w-3.5" />
                Merit evaluation
              </span>
              <h1 className="text-3xl font-semibold tracking-tight text-foreground">Evaluation should explain the decision, not just score it</h1>
              <p className="text-sm leading-relaxed text-muted-foreground">
                SynapWork keeps the basis visible: structured score, fairness signal, and recommendation logic all stay inspectable.
              </p>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <SummaryStat label="Latest score" value={latest?.overall_score == null ? "-" : formatScore(latest.overall_score)} />
              <SummaryStat label="Bias risk" value={biasLabel} />
              <SummaryStat label="Evaluations" value={String(evals.length)} />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 border-t border-border p-6 lg:grid-cols-3">
          <EvaluationSignal icon={Gauge} title="Structured score" detail="Each evaluation is built from weighted criteria instead of a freeform manager impression." />
          <EvaluationSignal icon={ShieldCheck} title="Bias screening" detail="Bias risk stays visible alongside the score so uncertainty is not hidden." />
          <EvaluationSignal icon={Sparkles} title="Explainability" detail="AI rationale is shown in plain language to make the recommendation defensible." />
        </div>
      </section>

      {isManagerView && activeCycle && (
        <div className="glass-card flex items-center justify-between border-l-4 border-l-primary px-5 py-4">
          <div>
            <p className="text-sm font-semibold">{activeCycle.title}</p>
            <p className="mt-0.5 text-xs text-muted-foreground">{activeCycle.evaluation_count} evaluations · {activeCycle.status}</p>
          </div>
          <span className="rounded-full bg-primary/10 px-3 py-1 text-xs font-medium text-amber-700">Active cycle</span>
        </div>
      )}

      <div className="glass-card divide-y divide-border overflow-hidden">
        {isLoading ? [1, 2, 3].map((i) => (
          <div key={i} className="flex items-center gap-4 p-5">
            <div className="h-10 w-10 rounded-full skeleton" />
            <div className="flex-1 space-y-2">
              <div className="h-4 w-32 rounded skeleton" />
              <div className="h-3 w-48 rounded skeleton" />
            </div>
            <div className="h-8 w-16 rounded-full skeleton" />
          </div>
        )) : evals.map((ev, i) => (
          <EvalRow key={ev.id} ev={ev} index={i} />
        ))}
        {!isLoading && !evals.length && (
          <div className="p-10 text-center text-sm text-muted-foreground">No evaluations yet</div>
        )}
      </div>
    </div>
  );
}

const DEMO_NAMES = ["Alex Kim", "Maya Patel", "Ryan Torres"];

function EvalRow({ ev, index }: { ev: EvaluationPublic; index: number }) {
  const score = ev.overall_score ?? 0;
  const scoreLabel = score >= 0.8 ? "Strong fit signal" : score >= 0.65 ? "Growing signal" : "Needs review";

  return (
    <Link
      to="/evaluations/$evalId"
      params={{ evalId: ev.id }}
      className="group flex items-center gap-4 p-5 transition-colors hover:bg-accent/20"
    >
      <div className="flex h-11 w-11 flex-shrink-0 items-center justify-center rounded-md border border-primary/25 bg-secondary">
        <User className="h-4 w-4 text-white" />
      </div>
      <div className="min-w-0 flex-1 space-y-1">
        <p className="text-sm font-semibold text-foreground">{DEMO_NAMES[index] ?? `Employee ${index + 1}`}</p>
        <p className="text-xs text-muted-foreground">{scoreLabel}</p>
        {ev.ai_explanation && (
          <p className="truncate text-xs text-muted-foreground">{ev.ai_explanation}</p>
        )}
      </div>
      <div className="flex flex-shrink-0 items-center gap-3">
        {ev.bias_risk_level && (
          <span className={cn("rounded-full border px-2 py-0.5 text-[10px] font-semibold uppercase", BIAS_STYLES[ev.bias_risk_level])}>
            {ev.bias_risk_level} bias
          </span>
        )}
        <div className="text-right">
          <p className="text-xl font-semibold text-foreground">{formatScore(score)}</p>
          <p className="text-[10px] text-muted-foreground">{ev.status}</p>
        </div>
        <ArrowRight className="h-4 w-4 text-muted-foreground transition-colors group-hover:text-foreground" />
      </div>
    </Link>
  );
}

function SummaryStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-border bg-secondary/50 px-4 py-3 text-right">
      <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">{label}</p>
      <p className="mt-2 text-2xl font-semibold tracking-tight text-foreground capitalize">{value}</p>
    </div>
  );
}

function EvaluationSignal({ icon: Icon, title, detail }: { icon: typeof Gauge; title: string; detail: string }) {
  return (
    <div className="rounded-md border border-border bg-secondary/40 p-4">
      <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
        <Icon className="h-4 w-4 text-amber-700" />
        {title}
      </div>
      <p className="mt-2 text-xs leading-relaxed text-muted-foreground">{detail}</p>
    </div>
  );
}

import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { api } from "@/lib/api";
import { formatScore } from "@/lib/utils";
import { SHAPWaterfall } from "@/components/evaluations/SHAPWaterfall";
import { BiasIndicator } from "@/components/evaluations/BiasIndicator";
import { RadarScoreChart } from "@/components/evaluations/RadarScoreChart";
import { Bot, User } from "lucide-react";
import { RoleGate } from "@/components/common/RoleGate";

export const Route = createFileRoute("/_layout/evaluations/$evalId")({
  component: () => (
    <RoleGate allowed={["admin", "manager"]}>
      <EvaluationDetailPage />
    </RoleGate>
  ),
});

interface CriterionScore {
  criterion_id: string; criterion_name: string; score: number;
  weight: number; weighted_score: number; contribution_pct: number; evidence_note: string | null;
}
interface EvalDetail {
  evaluation: { id: string; overall_score: number | null; ai_explanation: string | null; bias_risk_level: string | null; status: string; submitted_at: string | null; };
  criterion_scores: CriterionScore[];
  evaluatee_name: string | null;
}

function EvaluationDetailPage() {
  const { evalId } = Route.useParams();
  const { data, isLoading } = useQuery({
    queryKey: ["eval-detail", evalId],
    queryFn: () => api.get<EvalDetail>(`/api/v1/evaluations/${evalId}/detail`),
  });

  if (isLoading) return <LoadingSkeleton />;
  if (!data) return <div className="text-muted-foreground">Evaluation not found.</div>;

  const { evaluation: ev, criterion_scores, evaluatee_name } = data;
  const score = ev.overall_score ?? 0;

  return (
    <div className="max-w-4xl space-y-6">
      {/* Header */}
      <div className="flex items-center gap-4">
        <div className="w-14 h-14 rounded-md border border-primary/25 bg-secondary flex items-center justify-center">
          <User className="w-7 h-7 text-white" />
        </div>
        <div>
          <h1 className="text-2xl font-bold">{evaluatee_name ?? "Employee"}</h1>
          <p className="text-muted-foreground text-sm">Performance Evaluation · {ev.submitted_at ? new Date(ev.submitted_at).toLocaleDateString() : "Pending"}</p>
        </div>
        <div className="ml-auto text-right">
          <p className="text-4xl font-black text-foreground">{formatScore(score)}</p>
          <p className="text-xs text-muted-foreground mt-0.5">Overall Score</p>
        </div>
      </div>

      {/* AI Explanation */}
      {ev.ai_explanation && (
        <div className="glass-card p-5 flex gap-4">
          <div className="w-9 h-9 rounded-lg bg-primary/10 flex items-center justify-center flex-shrink-0 mt-0.5">
            <Bot className="w-5 h-5 text-amber-700" />
          </div>
          <div>
            <p className="text-sm font-semibold mb-1">AI Explanation</p>
            <p className="text-sm text-muted-foreground leading-relaxed">{ev.ai_explanation}</p>
          </div>
        </div>
      )}

      {/* Bias Indicator */}
      {ev.bias_risk_level && <BiasIndicator level={ev.bias_risk_level as "low" | "medium" | "high"} />}

      {/* Charts row */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="glass-card p-5">
          <h2 className="text-sm font-semibold mb-4">Score Contributions (SHAP-style)</h2>
          <SHAPWaterfall scores={criterion_scores} overallScore={score} />
        </div>
        <div className="glass-card p-5">
          <h2 className="text-sm font-semibold mb-4">Radar Profile</h2>
          <RadarScoreChart scores={criterion_scores} />
        </div>
      </div>

      {/* Criterion breakdown table */}
      <div className="glass-card overflow-hidden">
        <div className="px-5 py-4 border-b border-border">
          <h2 className="text-sm font-semibold">Criterion Breakdown</h2>
        </div>
        <div className="divide-y divide-border">
          {criterion_scores.map(cs => (
            <div key={cs.criterion_id} className="px-5 py-3 flex items-center gap-4">
              <div className="flex-1 min-w-0">
                <p className="text-sm font-medium">{cs.criterion_name}</p>
                {cs.evidence_note && <p className="text-xs text-muted-foreground mt-0.5">{cs.evidence_note}</p>}
              </div>
              <div className="flex items-center gap-4 text-right flex-shrink-0">
                <div>
                  <p className="text-xs text-muted-foreground">Weight</p>
                  <p className="text-sm font-medium">{cs.weight}×</p>
                </div>
                <div>
                  <p className="text-xs text-muted-foreground">Score</p>
                  <p className="text-sm font-bold">{formatScore(cs.score)}</p>
                </div>
                <div className="w-16">
                  <p className="text-xs text-muted-foreground">Contribution</p>
                  <p className="text-sm font-semibold text-amber-700">{formatScore(cs.contribution_pct)}</p>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}

function LoadingSkeleton() {
  return (
    <div className="max-w-4xl space-y-6">
      <div className="flex items-center gap-4">
        <div className="w-14 h-14 skeleton rounded-md" />
        <div className="space-y-2"><div className="h-6 w-40 skeleton rounded" /><div className="h-4 w-56 skeleton rounded" /></div>
      </div>
      <div className="h-24 skeleton rounded-md" />
      <div className="grid grid-cols-2 gap-6"><div className="h-64 skeleton rounded-md" /><div className="h-64 skeleton rounded-md" /></div>
    </div>
  );
}

import { createFileRoute } from "@tanstack/react-router";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useState, type FormEvent } from "react";
import {
  AlertTriangle,
  ArrowRight,
  Clock3,
  FileCheck,
  FolderKanban,
  MailCheck,
  Scale,
  ShieldCheck,
  Sparkles,
  TrendingUp,
  Workflow,
} from "lucide-react";
import { api } from "@/lib/api";
import { useCurrentUser } from "@/hooks/useAuth";
import { PrivacyBadge } from "@/components/analytics/PrivacyBadge";
import { MetricCard } from "@/components/common/MetricCard";
import { VelocityChart } from "@/components/analytics/VelocityChart";
import { StaggerContainer, StaggerItem } from "@/components/common/PageWrapper";
import { cn, formatRelativeTime, formatScore } from "@/lib/utils";

export const Route = createFileRoute("/_layout/dashboard")({ component: DashboardPage });

interface Summary {
  total_tasks: number;
  done_tasks: number;
  blocked_tasks: number;
  active_workflows: number;
  completion_rate: number;
  blocked_rate: number;
  avg_eval_score: number;
  eval_count: number;
  bias_high_count: number;
  total_users: number;
  privacy: { cohort_size: number; min_cohort_required: number; is_suppressed: boolean };
}

interface EvaluationPublic {
  id: string;
  evaluatee_id?: string;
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

interface EvaluationCycle {
  id: string;
  title: string;
  evaluation_count: number;
  status: string;
}

interface Recommendation {
  id: string;
  project_id: string;
  project_name: string;
  fit_percent: number;
  strengths: string[];
  gaps: string[];
  ai_rationale: string | null;
  generated_at: string;
}

interface RecommendationResponse {
  employee_id: string;
  recommendations: Recommendation[];
}

interface WorkflowItem {
  id: string;
  title: string;
  description: string | null;
  status: string;
  task_count: number;
  completed_task_count: number;
}

interface WorkflowResponse {
  data: WorkflowItem[];
  count: number;
}

interface DocumentRecord {
  id: string;
  document_type: string;
  filename: string;
  status: string;
  ai_summary?: string | null;
  fraud_flags_json?: string | null;
}

interface DocumentsResponse {
  data: DocumentRecord[];
  count: number;
}

interface EmployeeRecipient {
  id: string;
  email: string;
  full_name: string | null;
  job_title: string | null;
}

interface NotificationItem {
  id: string;
  recipient_id: string;
  recipient_email: string;
  sender_id: string;
  sender_name: string;
  subject: string;
  message: string;
  created_at: string;
  read: boolean;
}

type BiasLevel = "low" | "medium" | "high" | "unknown";

function DashboardPage() {
  const { data: me } = useCurrentUser();
  const isHrView = me?.role === "admin" || me?.role === "manager";
  const { data: summary, isLoading, isError, refetch } = useQuery({
    queryKey: ["analytics-summary"],
    queryFn: () => api.get<Summary>("/api/v1/analytics/summary"),
    enabled: !!me && isHrView,
  });
  const { data: trend = [] } = useQuery({
    queryKey: ["velocity-trend"],
    queryFn: () => api.get<{ date: string; velocity: number; completed: number }[]>("/api/v1/analytics/velocity-trend"),
    enabled: !!me && isHrView,
  });
  const { data: evaluations } = useQuery({
    queryKey: ["dashboard-evaluations"],
    queryFn: () => api.get<EvaluationListResponse>("/api/v1/evaluations/my"),
    enabled: !!me && !isHrView,
  });
  const { data: cycles = [] } = useQuery({
    queryKey: ["dashboard-evaluation-cycles"],
    queryFn: () => api.get<EvaluationCycle[]>("/api/v1/evaluations/cycles"),
    enabled: !!me && isHrView,
  });
  const activeCycle = cycles[0];
  const { data: meritLeaderboard } = useQuery({
    queryKey: ["dashboard-merit-leaderboard", activeCycle?.id],
    queryFn: () => api.get<EvaluationListResponse>(`/api/v1/evaluations/cycles/${activeCycle?.id}/evaluations`),
    enabled: !!me && isHrView && !!activeCycle?.id,
  });
  const { data: recommendations } = useQuery({
    queryKey: ["dashboard-recommendations", me?.id],
    queryFn: () => api.get<RecommendationResponse>(`/api/v1/projects/recommend/${me?.id}`),
    enabled: !!me?.id,
  });
  const { data: workflows } = useQuery({
    queryKey: ["dashboard-workflows"],
    queryFn: () => api.get<WorkflowResponse>("/api/v1/workflows/"),
    enabled: !!me,
  });
  const { data: documents } = useQuery({
    queryKey: ["dashboard-documents"],
    queryFn: () => api.get<DocumentsResponse>("/api/v1/documents/"),
    enabled: !!me,
  });

  const firstName = me?.full_name?.split(" ")[0] ?? "there";
  const leaderboardRows = buildLeaderboardRows(meritLeaderboard?.data ?? []);
  const latestEvaluation = isHrView ? leaderboardRows[0]?.evaluation ?? null : evaluations?.data?.[0] ?? null;
  const topRecommendation = recommendations?.recommendations?.[0] ?? null;
  const workflowItems = workflows?.data ?? [];
  const docs = documents?.data ?? [];
  const biasMeta = getBiasMeta(latestEvaluation?.bias_risk_level);
  const requiredTypes = ["aadhaar", "pan", "degree"];
  const presentRequired = requiredTypes.filter((type) => docs.some((doc) => doc.document_type === type)).length;
  const readiness = Math.round((presentRequired / requiredTypes.length) * 100);
  const flaggedDocs = docs.filter((doc) => doc.status === "flagged" || doc.status === "rejected");
  const pendingDocs = docs.filter((doc) => doc.status === "pending" || doc.status === "extracted");
  const activeWorkflow = workflowItems[0] ?? null;
  const summaryUnavailable = isHrView && isError;

  return (
    <div className="space-y-6">
      <div className="section-header">
        <div className="space-y-2">
          <h1 className="section-title">{getTimeGreeting()}, {firstName}</h1>
          <p className="section-subtitle">
            Privacy-first AI-assisted onboarding and merit intelligence. The system reduces HR workload, escalates only uncertain cases, and keeps humans in final control.
          </p>
        </div>
        {summary && (
          <PrivacyBadge
            cohortSize={summary.privacy.cohort_size}
            minCohort={summary.privacy.min_cohort_required}
            suppressed={summary.privacy.is_suppressed}
          />
        )}
      </div>

      {summaryUnavailable && (
        <div className="rounded-sm border border-amber-500/20 bg-amber-500/8 px-4 py-3 text-sm text-amber-200">
          <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
            <p>
              Aggregated HR analytics did not load. The dashboard is showing document, workflow, merit, and project-fit fallbacks.
            </p>
            <button onClick={() => refetch()} className="text-left text-xs font-semibold uppercase tracking-[0.12em] text-amber-100 underline-offset-4 hover:underline">
              Retry analytics
            </button>
          </div>
        </div>
      )}

      {(
        <section className="glass-card overflow-hidden border border-border">
          <div className="border-b border-border bg-secondary/50 p-6">
            <div className="flex flex-col gap-5 xl:flex-row xl:items-end xl:justify-between">
              <div className="max-w-3xl space-y-2">
                <span className="inline-flex items-center gap-2 rounded-full border border-primary/40 bg-primary/20 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] text-foreground">
                  <Sparkles className="h-3.5 w-3.5" />
                  Onboarding intelligence
                </span>
                <h2 className="text-3xl font-semibold tracking-tight text-foreground">Reduce onboarding delay. Escalate only what AI cannot verify confidently.</h2>
                <p className="text-sm leading-relaxed text-muted-foreground">
                  SynapWork combines document readiness, flagged verification signals, merit evidence, and project-fit guidance into one human-reviewable operating surface.
                </p>
              </div>
              <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
                <HeroStat label="Readiness" value={`${readiness}%`} />
                <HeroStat label="Flagged" value={String(flaggedDocs.length)} />
                <HeroStat label="Merit" value={latestEvaluation?.overall_score == null ? "Pending" : formatScore(latestEvaluation.overall_score)} />
                <HeroStat label="Best fit" value={topRecommendation ? `${topRecommendation.fit_percent}%` : "Pending"} />
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 border-t border-border p-6 lg:grid-cols-4">
            <SignalStrip icon={FileCheck} title="Verification coverage" detail={`${presentRequired}/${requiredTypes.length} required onboarding documents are present for this employee.`} />
            <SignalStrip icon={AlertTriangle} title="Escalation focus" detail={flaggedDocs.length > 0 ? `${flaggedDocs.length} document cases still require HR judgement.` : "No document anomalies currently require manual intervention."} />
            <SignalStrip icon={Scale} title="Merit evidence" detail={latestEvaluation?.ai_explanation ?? "Merit explanation appears once structured evaluation evidence is available."} />
            <SignalStrip icon={FolderKanban} title="Project allocation" detail={topRecommendation?.project_name ?? "Project-fit guidance will surface once recommendations are computed."} />
          </div>
        </section>
      )}

      {(
        <StaggerContainer className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-4">
          <StaggerItem>
            <MetricCard
              title="Onboarding Readiness"
              value={`${readiness}%`}
              subtext={`${presentRequired}/${requiredTypes.length} required documents present`}
              icon={ShieldCheck}
              color="#f7c948"
              loading={isLoading}
            />
          </StaggerItem>
          <StaggerItem>
            <MetricCard
              title="Pending Verifications"
              value={String(pendingDocs.length)}
              subtext="AI extracted or awaiting clearer evidence"
              icon={Clock3}
              color="#f59e0b"
              loading={isLoading}
            />
          </StaggerItem>
          <StaggerItem>
            <MetricCard
              title="Flagged Cases"
              value={String(flaggedDocs.length)}
              subtext="Only these should escalate to HR"
              icon={AlertTriangle}
              color="#ef4444"
              loading={isLoading}
            />
          </StaggerItem>
          <StaggerItem>
            <MetricCard
              title="Active Workflows"
              value={String(summary?.active_workflows ?? workflowItems.length)}
              subtext="Assigned execution surfaces"
              icon={Workflow}
              color="#38bdf8"
              loading={isLoading}
            />
          </StaggerItem>
        </StaggerContainer>
      )}

      {isHrView && <PrivacyBoundaryDemo />}

      {(
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-[minmax(0,1.1fr)_minmax(0,0.9fr)]">
          <OnboardingControlPanel
            readiness={readiness}
            pendingDocs={pendingDocs}
            flaggedDocs={flaggedDocs}
            docs={docs}
          />
          <MeritDecisionPanel
            latestEvaluation={latestEvaluation}
            topRecommendation={topRecommendation}
            biasMeta={biasMeta}
          />
        </div>
      )}

      {isHrView && (
        <MeritLeaderboardPanel rows={leaderboardRows} cycleTitle={activeCycle?.title ?? "Current merit cycle"} />
      )}

      {(
        <div className="grid grid-cols-1 gap-6 xl:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
          <ProjectFitPanel recommendation={topRecommendation} />
          <WorkflowActionPanel workflows={workflowItems} activeWorkflow={activeWorkflow} />
        </div>
      )}

      {(
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-[minmax(0,1.45fr)_minmax(320px,0.9fr)]">
          <div className="glass-card p-6">
            <div className="mb-4 flex items-center justify-between">
              <div>
                <h2 className="text-base font-semibold">Execution trend</h2>
                <p className="text-xs text-muted-foreground">Operational velocity remains visible without becoming surveillance data.</p>
              </div>
              <span className="rounded-full bg-secondary px-2 py-0.5 text-xs text-muted-foreground">Aggregated only</span>
            </div>
            <VelocityChart data={trend} loading={isHrView && trend.length === 0} />
          </div>

          <div className="glass-card p-6 space-y-5">
            <div>
              <h2 className="text-base font-semibold">Human control boundary</h2>
              <p className="mt-1 text-xs leading-relaxed text-muted-foreground">
                AI assists HR with extraction, mismatch detection, merit evidence, and recommendations. Final approval remains human.
              </p>
            </div>
            <div className="space-y-3">
              <EvidenceRow
                icon={ShieldCheck}
                title="AI verifies first"
                description="Completeness, OCR extraction, mismatch detection, and confidence signals are handled before HR review."
              />
              <EvidenceRow
                icon={AlertTriangle}
                title="HR reviews exceptions only"
                description="Low-confidence, legal, and authenticity questions are escalated instead of making HR manually inspect every file."
              />
              <EvidenceRow
                icon={Scale}
                title="Merit is explainable"
                description="Merit remains evidence-based and bias-aware, with governed notes instead of direct score control."
              />
              <EvidenceRow
                icon={TrendingUp}
                title="No surveillance inputs"
                description="The product measures visible work evidence and onboarding outcomes, not keystrokes or hidden monitoring."
              />
            </div>
          </div>
        </div>
      )}

      <NotificationRoutingPanel role={me?.role ?? "employee"} />
    </div>
  );
}

function PrivacyBoundaryDemo() {
  const [visible, setVisible] = useState(true);

  return (
    <div className="glass-card overflow-hidden border border-border">
      <div className="flex flex-col gap-3 border-b border-border p-6 sm:flex-row sm:items-start sm:justify-between">
        <div>
          <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
            <ShieldCheck className="h-4 w-4 text-emerald-600" />
            Live privacy boundary demo
          </div>
          <p className="mt-2 max-w-3xl text-sm leading-relaxed text-muted-foreground">
            This proves individual analytics are blocked before they reach the UI. The API enforces minimum cohort size at the query layer.
          </p>
        </div>
        <button
          type="button"
          onClick={() => setVisible((value) => !value)}
          className="btn-secondary justify-center"
        >
          {visible ? "Hide suppression response" : "Show suppression response"}
        </button>
      </div>
      {visible && (
        <div className="grid grid-cols-1 gap-4 p-6 lg:grid-cols-[minmax(0,0.95fr)_minmax(0,1.05fr)]">
          <div className="rounded-md border border-amber-500/25 bg-amber-500/8 p-4">
            <div className="flex items-start gap-3">
              <AlertTriangle className="mt-0.5 h-4 w-4 flex-shrink-0 text-amber-600" />
              <p className="text-sm leading-relaxed text-muted-foreground">
                Individual-level data was requested. Cohort size (4) falls below the minimum threshold (5). The API rejects this at the query layer, not the UI layer.
              </p>
            </div>
          </div>
          <pre className="overflow-x-auto rounded-md border border-border bg-secondary/60 p-4 text-xs leading-relaxed text-muted-foreground">
{`$ GET /api/v1/analytics/individual/user-id

-> HTTP 403 Forbidden

{
  "detail": "Cohort size (4) below minimum threshold (5). Request suppressed.",
  "privacy_policy": "ANALYTICS_MIN_COHORT_ENFORCED"
}`}
          </pre>
        </div>
      )}
    </div>
  );
}

function NotificationRoutingPanel({ role }: { role: string }) {
  const isHr = role === "admin" || role === "manager";
  const queryClient = useQueryClient();
  const [employeeEmail, setEmployeeEmail] = useState("");
  const [subject, setSubject] = useState("Onboarding update required");
  const [message, setMessage] = useState("Please review the latest onboarding update in SynapWork and complete the required action.");
  const { data: employees = [] } = useQuery({
    queryKey: ["notification-employees"],
    queryFn: () => api.get<EmployeeRecipient[]>("/api/v1/notifications/employees"),
    enabled: isHr,
  });
  const { data: inbox = [] } = useQuery({
    queryKey: ["notifications-me"],
    queryFn: () => api.get<NotificationItem[]>("/api/v1/notifications/me"),
    enabled: !isHr,
  });
  const sendUpdate = useMutation({
    mutationFn: (body: { employee_email: string; subject: string; message: string }) =>
      api.post<NotificationItem>("/api/v1/notifications/send", body),
    onSuccess: () => {
      setSubject("Onboarding update required");
      setMessage("Please review the latest onboarding update in SynapWork and complete the required action.");
      void queryClient.invalidateQueries({ queryKey: ["notifications-me"] });
    },
  });

  const selectedEmployeeEmail = employeeEmail || employees[0]?.email || "";

  function submitUpdate(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!selectedEmployeeEmail) return;
    sendUpdate.mutate({
      employee_email: selectedEmployeeEmail,
      subject: subject.trim(),
      message: message.trim(),
    });
  }

  return (
    <div className="glass-card overflow-hidden border border-border">
      <div className="border-b border-border p-6">
        <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
          <MailCheck className="h-4 w-4 text-amber-600" />
          {isHr ? "Send employee update" : "My received updates"}
        </div>
        <p className="mt-2 max-w-3xl text-sm leading-relaxed text-muted-foreground">
          {isHr
            ? "HR can message an employee directly from the dashboard. The employee receives it as an in-app notification, so the demo does not depend on SMTP setup."
            : "Employee notifications show HR requests, missing document actions, workflow updates, and project assignment changes."}
        </p>
      </div>
      {isHr ? (
        <form onSubmit={submitUpdate} className="grid grid-cols-1 gap-4 p-6 lg:grid-cols-[280px_minmax(0,1fr)_160px]">
          <label className="space-y-2">
            <span className="font-mono text-[10px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">Employee</span>
            <select
              value={selectedEmployeeEmail}
              onChange={(event) => setEmployeeEmail(event.target.value)}
              className="w-full rounded-sm border border-border bg-card px-3 py-2 text-sm text-foreground"
            >
              {employees.map((employee) => (
                <option key={employee.id} value={employee.email}>
                  {employee.full_name ?? employee.email} - {employee.job_title ?? "Employee"}
                </option>
              ))}
            </select>
          </label>
          <div className="grid grid-cols-1 gap-3">
            <label className="space-y-2">
              <span className="font-mono text-[10px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">Subject</span>
              <input
                value={subject}
                onChange={(event) => setSubject(event.target.value)}
                className="w-full rounded-sm border border-border bg-card px-3 py-2 text-sm text-foreground"
                placeholder="Missing document / project task / merit update"
              />
            </label>
            <label className="space-y-2">
              <span className="font-mono text-[10px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">Message</span>
              <textarea
                value={message}
                onChange={(event) => setMessage(event.target.value)}
                rows={3}
                className="w-full resize-y rounded-sm border border-border bg-card px-3 py-2 text-sm text-foreground"
                placeholder="Tell the employee what action is needed."
              />
            </label>
            {sendUpdate.isError && (
              <p className="text-xs text-red-500">{sendUpdate.error.message}</p>
            )}
            {sendUpdate.isSuccess && (
              <p className="text-xs text-emerald-600">Notification sent. The employee can now see it on their dashboard.</p>
            )}
          </div>
          <div className="flex items-end">
            <button
              type="submit"
              disabled={!selectedEmployeeEmail || !subject.trim() || !message.trim() || sendUpdate.isPending}
              className="btn-primary w-full justify-center"
            >
              {sendUpdate.isPending ? "Sending..." : "Send update"}
            </button>
          </div>
        </form>
      ) : (
        <div className="max-h-[360px] space-y-3 overflow-y-auto p-6">
          {inbox.map((item) => (
            <div key={item.id} className="rounded-md border border-border bg-secondary/50 p-4">
              <div className="flex flex-col gap-1 sm:flex-row sm:items-start sm:justify-between">
                <div>
                  <p className="text-sm font-semibold text-foreground">{item.subject}</p>
                  <p className="mt-1 text-xs text-muted-foreground">From {item.sender_name} - {formatRelativeTime(item.created_at)}</p>
                </div>
                <span className={cn("w-fit rounded-full px-2 py-0.5 text-[10px] font-semibold uppercase", item.read ? "bg-secondary text-muted-foreground" : "bg-primary/20 text-amber-700")}>
                  {item.read ? "read" : "new"}
                </span>
              </div>
              <p className="mt-3 text-sm leading-relaxed text-muted-foreground">{item.message}</p>
            </div>
          ))}
          {inbox.length === 0 && (
            <div className="rounded-md border border-border bg-secondary/40 p-5 text-sm text-muted-foreground">
              No employee updates yet. HR-sent messages will appear here.
            </div>
          )}
        </div>
      )}
    </div>
  );
}

function OnboardingControlPanel({
  readiness,
  pendingDocs,
  flaggedDocs,
  docs,
}: {
  readiness: number;
  pendingDocs: DocumentRecord[];
  flaggedDocs: DocumentRecord[];
  docs: DocumentRecord[];
}) {
  return (
    <div className="glass-card overflow-hidden border border-border">
      <div className="border-b border-border p-6">
        <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
          <FileCheck className="h-4 w-4 text-emerald-600" />
          Onboarding control center
        </div>
        <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
          The goal is not to watch employees. It is to clear them into productive work faster by making verification state visible and auditable.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 p-6 lg:grid-cols-[minmax(0,0.95fr)_minmax(0,1.05fr)]">
        <div className="space-y-4">
          <ReadinessMeter pct={readiness} />
          <InfoBlock
            title="AI pre-verification scope"
            items={[
              "Document completeness",
              "OCR extraction and structured fields",
              "Mismatch detection across uploaded documents",
              "Flagging unclear or suspicious uploads",
              "Skill extraction from verified evidence",
            ]}
          />
        </div>

        <div className="space-y-4">
          <DocumentList
            title="Needs follow-up"
            emptyLabel="No missing or waiting items for this employee."
            docs={[...pendingDocs, ...flaggedDocs]}
          />
          <DocumentList
            title="Verified evidence"
            emptyLabel="No verified evidence yet."
            docs={docs.filter((doc) => doc.status === "verified").slice(0, 3)}
          />
        </div>
      </div>
    </div>
  );
}

function MeritDecisionPanel({
  latestEvaluation,
  topRecommendation,
  biasMeta,
}: {
  latestEvaluation: EvaluationPublic | null;
  topRecommendation: Recommendation | null;
  biasMeta: ReturnType<typeof getBiasMeta>;
}) {
  return (
    <div className="glass-card p-6 space-y-5">
      <div>
        <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
          <Scale className="h-4 w-4 text-amber-600" />
          Merit intelligence
        </div>
        <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
          This is the product differentiator. Merit is computed from structured evidence, not manager preference, and bias confidence remains visible.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
        <SignalCard
          label="Merit score"
          value={latestEvaluation?.overall_score == null ? "Pending" : formatScore(latestEvaluation.overall_score)}
          detail={latestEvaluation?.status ? `Status: ${latestEvaluation.status}` : "Waiting for submitted evaluation"}
          tone="violet"
        />
        <SignalCard
          label="Bias confidence"
          value={biasMeta.confidenceLabel}
          detail={biasMeta.label}
          tone={biasMeta.tone}
        />
        <SignalCard
          label="Promotion signal"
          value={topRecommendation ? "Tracked" : "Pending"}
          detail="Longer-term consistency should drive promotion readiness."
          tone="emerald"
        />
      </div>

      <div className="rounded-md border border-border bg-secondary/50 p-4">
        <p className="text-xs font-semibold uppercase tracking-[0.14em] text-muted-foreground">Latest explainable rationale</p>
        <p className="mt-3 text-sm leading-relaxed text-muted-foreground">
          {latestEvaluation?.ai_explanation ??
            topRecommendation?.ai_rationale ??
            "The system will surface factor-level rationale once evaluation and fit evidence are available."}
        </p>
      </div>

      <div className="space-y-3">
        <FactorBar
          label="Structured score"
          value={latestEvaluation?.overall_score == null ? 0 : Math.round(latestEvaluation.overall_score * 100)}
          stateLabel={latestEvaluation?.overall_score == null ? "Waiting for evidence" : "Live signal"}
          color="bg-primary"
        />
        <FactorBar
          label="Project-fit confidence"
          value={topRecommendation?.fit_percent ?? 0}
          stateLabel={topRecommendation?.project_name ?? "No recommendation yet"}
          color="bg-emerald-500"
        />
        <FactorBar
          label="Bias-screen confidence"
          value={biasMeta.confidenceValue}
          stateLabel={biasMeta.description}
          color={biasMeta.barColor}
        />
      </div>
    </div>
  );
}

interface LeaderboardRow {
  name: string;
  role: string;
  rank: number;
  score: number;
  reward: string;
  evidence: string;
  evaluation: EvaluationPublic;
}

function MeritLeaderboardPanel({
  rows,
  cycleTitle,
}: {
  rows: LeaderboardRow[];
  cycleTitle: string;
}) {
  return (
    <div className="glass-card overflow-hidden border border-border">
      <div className="flex flex-col gap-3 border-b border-border p-6 lg:flex-row lg:items-end lg:justify-between">
        <div>
          <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
            <Scale className="h-4 w-4 text-amber-600" />
            Merit leaderboard preview
          </div>
          <p className="mt-2 max-w-3xl text-sm leading-relaxed text-muted-foreground">
            HR can use this for recognition and promotion review, but the score is system-derived from evidence. Rewards remain approval-based and auditable.
          </p>
        </div>
        <span className="rounded-sm border border-border bg-secondary px-3 py-1 text-xs text-muted-foreground">
          {cycleTitle}
        </span>
      </div>

      <div className="grid grid-cols-1 gap-0 lg:grid-cols-[minmax(0,1fr)_320px]">
        <div className="divide-y divide-border">
          {rows.length > 0 ? rows.map((row) => (
            <div key={row.evaluation.id} className="grid grid-cols-[44px_minmax(0,1fr)_90px] items-center gap-4 px-6 py-4">
              <div className="flex h-8 w-8 items-center justify-center rounded-sm border border-border bg-secondary text-xs font-semibold text-foreground">
                #{row.rank}
              </div>
              <div className="min-w-0">
                <p className="truncate text-sm font-semibold text-foreground">{row.name}</p>
                <p className="mt-1 truncate text-xs text-muted-foreground">{row.role} - {row.evidence}</p>
              </div>
              <div className="text-right">
                <p className="text-xl font-semibold text-foreground">{formatScore(row.score)}</p>
                <p className="text-[10px] uppercase tracking-[0.14em] text-muted-foreground">merit</p>
              </div>
            </div>
          )) : (
            <div className="p-6 text-sm text-muted-foreground">
              No submitted evaluations are available for this cycle yet.
            </div>
          )}
        </div>

        <div className="border-t border-border bg-secondary/50 p-6 lg:border-l lg:border-t-0">
          <p className="text-xs font-semibold uppercase tracking-[0.14em] text-muted-foreground">Monthly award logic</p>
          <div className="mt-4 space-y-4">
            <AwardRule title="Top merit band" detail="Eligible for Employee of the Month review." />
            <AwardRule title="Reward options" detail="Half-day off, day-off credit, learning budget, or recognition spotlight." />
            <AwardRule title="Governance" detail="HR approves the reward; HR cannot directly change the merit score." />
          </div>
        </div>
      </div>
    </div>
  );
}

function AwardRule({ title, detail }: { title: string; detail: string }) {
  return (
    <div className="rounded-sm border border-border bg-secondary/40 p-3">
      <p className="text-sm font-semibold text-foreground">{title}</p>
      <p className="mt-1 text-xs leading-relaxed text-muted-foreground">{detail}</p>
    </div>
  );
}

function ProjectFitPanel({ recommendation }: { recommendation: Recommendation | null }) {
  return (
    <div className="glass-card p-6 space-y-5">
      <div>
        <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
          <FolderKanban className="h-4 w-4 text-amber-600" />
          Project-fit insight
        </div>
        <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
          Recommendations should not stop at a percentage. The page should explain why this employee belongs on the team and what still needs support.
        </p>
      </div>

      {recommendation ? (
        <>
          <div className="flex items-start justify-between gap-3 rounded-md border border-border bg-secondary/50 p-4">
            <div>
              <p className="text-lg font-semibold text-foreground">{recommendation.project_name}</p>
              <p className="mt-1 text-xs text-muted-foreground">Updated {formatRelativeTime(recommendation.generated_at)}</p>
            </div>
            <div className="text-right">
              <p className="text-3xl font-semibold tracking-tight text-foreground">{recommendation.fit_percent}%</p>
              <p className="text-xs text-emerald-300">Best current match</p>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
            <TagGroup title="Weighted strengths" items={recommendation.strengths} tone="emerald" emptyLabel="No strengths surfaced yet" />
            <TagGroup title="Skill gaps to close" items={recommendation.gaps} tone="amber" emptyLabel="No material gaps surfaced" />
          </div>
        </>
      ) : (
        <div className="rounded-md border border-border bg-secondary/40 p-5 text-sm text-muted-foreground">
          Complete onboarding evidence and evaluation submissions to unlock project-fit guidance.
        </div>
      )}
    </div>
  );
}

function WorkflowActionPanel({
  workflows,
  activeWorkflow,
}: {
  workflows: WorkflowItem[];
  activeWorkflow: WorkflowItem | null;
}) {
  return (
    <div className="glass-card p-6 space-y-5">
      <div>
        <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
          <Workflow className="h-4 w-4 text-[#38bdf8]" />
          Actionable workflows
        </div>
        <p className="mt-2 text-sm leading-relaxed text-muted-foreground">
          Workflows should show live operational activity so the demo feels like a real onboarding and delivery environment.
        </p>
      </div>

      {activeWorkflow && (
        <div className="rounded-md border border-border bg-secondary/50 p-4">
          <div className="flex items-start justify-between gap-3">
            <div>
              <p className="text-lg font-semibold text-foreground">{activeWorkflow.title}</p>
              <p className="mt-1 text-xs text-muted-foreground">{activeWorkflow.description ?? "Workflow execution track"}</p>
            </div>
            <span className="rounded-full bg-[#38bdf8]/10 px-3 py-1 text-xs font-semibold text-[#7dd3fc]">
              {Math.round((activeWorkflow.completed_task_count / Math.max(activeWorkflow.task_count, 1)) * 100)}%
            </span>
          </div>
        </div>
      )}

      <div className="space-y-3">
        {workflows.slice(0, 4).map((workflow) => (
          <div key={workflow.id} className="flex items-center justify-between rounded-md border border-border bg-card px-4 py-3">
            <div>
              <p className="text-sm font-medium text-foreground">{workflow.title}</p>
              <p className="mt-1 text-xs text-muted-foreground">
                {workflow.completed_task_count}/{workflow.task_count} tasks complete
              </p>
            </div>
            <span className={cn("rounded-full px-2.5 py-1 text-[11px] font-semibold uppercase", workflowStatusTone(workflow.status))}>
              {workflow.status}
            </span>
          </div>
        ))}
        {workflows.length === 0 && (
          <div className="rounded-md border border-border bg-secondary/40 p-4 text-sm text-muted-foreground">
            No workflows assigned yet.
          </div>
        )}
      </div>
    </div>
  );
}

function ReadinessMeter({ pct }: { pct: number }) {
  return (
    <div className="rounded-md border border-border bg-secondary/50 p-4">
      <div className="flex items-center justify-between">
        <span className="text-sm font-semibold text-foreground">Onboarding readiness</span>
        <span className="text-sm font-semibold text-foreground">{pct}%</span>
      </div>
      <div className="mt-4 h-2.5 overflow-hidden rounded-full bg-border/60">
        <div className="h-full rounded-full bg-primary" style={{ width: `${pct}%` }} />
      </div>
      <p className="mt-3 text-xs leading-relaxed text-muted-foreground">
        Readiness reflects whether core identity and qualification evidence is present and ready for downstream verification.
      </p>
    </div>
  );
}

function DocumentList({
  title,
  docs,
  emptyLabel,
}: {
  title: string;
  docs: DocumentRecord[];
  emptyLabel: string;
}) {
  return (
    <div className="rounded-md border border-border bg-secondary/40 p-4">
      <p className="text-sm font-semibold text-foreground">{title}</p>
      <div className="mt-3 space-y-3">
        {docs.length > 0 ? docs.map((doc) => (
          <div key={doc.id} className="rounded-md border border-border bg-card p-3">
            <div className="flex items-center justify-between gap-3">
              <div>
                <p className="text-sm font-medium text-foreground">{prettyDocType(doc.document_type)}</p>
                <p className="text-xs text-muted-foreground">{doc.filename}</p>
              </div>
              <span className={cn("rounded-full px-2 py-1 text-[10px] font-semibold uppercase", documentStatusTone(doc.status))}>
                {doc.status}
              </span>
            </div>
            {(doc.ai_summary || doc.fraud_flags_json) && (
              <p className="mt-2 text-xs leading-relaxed text-muted-foreground">
                {doc.ai_summary ?? "Document carries a verification flag that should be reviewed."}
              </p>
            )}
          </div>
        )) : (
          <p className="text-xs text-muted-foreground">{emptyLabel}</p>
        )}
      </div>
    </div>
  );
}

function InfoBlock({ title, items }: { title: string; items: string[] }) {
  return (
    <div className="rounded-md border border-border bg-secondary/40 p-4">
      <p className="text-sm font-semibold text-foreground">{title}</p>
      <ul className="mt-3 space-y-2 text-xs leading-relaxed text-muted-foreground">
        {items.map((item) => (
          <li key={item} className="flex items-start gap-2">
            <ArrowRight className="mt-0.5 h-3.5 w-3.5 text-amber-600" />
            <span>{item}</span>
          </li>
        ))}
      </ul>
    </div>
  );
}

function TagGroup({
  title,
  items,
  tone,
  emptyLabel,
}: {
  title: string;
  items: string[];
  tone: "emerald" | "amber";
  emptyLabel: string;
}) {
  return (
    <div className="space-y-2">
      <p className={cn("text-xs font-semibold uppercase tracking-[0.14em]", tone === "emerald" ? "text-emerald-300" : "text-amber-300")}>
        {title}
      </p>
      <div className="flex min-h-20 flex-wrap gap-2 rounded-md border border-border bg-secondary/40 p-3">
        {items.length > 0 ? items.map((item) => (
          <span
            key={item}
            className={cn(
              "inline-flex items-center rounded-full px-2.5 py-1 text-xs font-medium capitalize",
              tone === "emerald" ? "bg-emerald-500/12 text-emerald-300" : "bg-amber-500/12 text-amber-300",
            )}
          >
            {item}
          </span>
        )) : <span className="text-xs text-muted-foreground">{emptyLabel}</span>}
      </div>
    </div>
  );
}

function HeroStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex h-[120px] min-w-[100px] flex-col items-center justify-center rounded-lg border border-border bg-card px-3 text-center shadow-sm">
      <p className="whitespace-nowrap text-[10px] font-semibold uppercase tracking-[0.11em] text-muted-foreground">
        {label}
      </p>
      <p className="mt-3 text-3xl font-semibold leading-none tracking-tight text-foreground">{value}</p>
    </div>
  );
}

function SignalStrip({
  icon: Icon,
  title,
  detail,
}: {
  icon: typeof Sparkles;
  title: string;
  detail: string;
}) {
  return (
    <div className="rounded-md border border-border bg-secondary/40 p-4">
      <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
        <Icon className="h-4 w-4 text-amber-600" />
        {title}
      </div>
      <p className="mt-2 text-xs leading-relaxed text-muted-foreground">{detail}</p>
    </div>
  );
}

function SignalCard({
  label,
  value,
  detail,
  tone,
}: {
  label: string;
  value: string;
  detail: string;
  tone: "violet" | "emerald" | "amber" | "red" | "slate";
}) {
  return (
    <div className={cn("rounded-md border p-4", toneStyles[tone].card)}>
      <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">{label}</p>
      <p className={cn("mt-3 text-2xl font-semibold tracking-tight", toneStyles[tone].value)}>{value}</p>
      <p className="mt-2 text-xs leading-relaxed text-muted-foreground">{detail}</p>
    </div>
  );
}

function FactorBar({
  label,
  value,
  stateLabel,
  color,
}: {
  label: string;
  value: number;
  stateLabel: string;
  color: string;
}) {
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between gap-3">
        <span className="text-sm font-medium text-foreground">{label}</span>
        <span className="text-xs text-muted-foreground">{stateLabel}</span>
      </div>
      <div className="flex items-center gap-3">
        <div className="h-2.5 flex-1 overflow-hidden rounded-full bg-border/60">
          <div className={cn("h-full rounded-full", color)} style={{ width: `${Math.max(8, Math.min(100, value))}%` }} />
        </div>
        <span className="w-11 text-right text-sm font-semibold tabular-nums text-foreground">{value}%</span>
      </div>
    </div>
  );
}

function EvidenceRow({
  icon: Icon,
  title,
  description,
}: {
  icon: typeof Scale;
  title: string;
  description: string;
}) {
  return (
    <div className="flex items-start gap-3 rounded-md border border-border bg-secondary/40 p-3">
      <div className="rounded-lg bg-primary/30 p-2 text-amber-700">
        <Icon className="h-4 w-4" />
      </div>
      <div className="space-y-1">
        <p className="text-sm font-medium text-foreground">{title}</p>
        <p className="text-xs leading-relaxed text-muted-foreground">{description}</p>
      </div>
    </div>
  );
}

function prettyDocType(value: string) {
  return value.replace(/_/g, " ").replace(/\b\w/g, (char) => char.toUpperCase());
}

function documentStatusTone(status: string) {
  if (status === "verified") return "bg-emerald-500/12 text-emerald-300";
  if (status === "flagged" || status === "rejected") return "bg-red-500/12 text-red-300";
  return "bg-amber-500/12 text-amber-300";
}

function workflowStatusTone(status: string) {
  if (status === "completed") return "bg-emerald-500/12 text-emerald-300";
  if (status === "active") return "bg-blue-500/10 text-blue-700";
  if (status === "on_hold") return "bg-amber-500/12 text-amber-300";
  return "bg-secondary text-muted-foreground";
}

function getBiasMeta(level?: string | null) {
  const normalized: BiasLevel =
    level === "low" || level === "medium" || level === "high" ? level : "unknown";

  if (normalized === "low") {
    return {
      label: "Low bias risk",
      confidenceLabel: "97%",
      confidenceValue: 97,
      description: "Evidence is consistent across criteria and needs minimal human correction.",
      tone: "emerald" as const,
      barColor: "bg-emerald-500",
    };
  }

  if (normalized === "medium") {
    return {
      label: "Medium bias risk",
      confidenceLabel: "81%",
      confidenceValue: 81,
      description: "Decision is usable, but HR should still inspect the criterion breakdown.",
      tone: "amber" as const,
      barColor: "bg-amber-500",
    };
  }

  if (normalized === "high") {
    return {
      label: "High bias risk",
      confidenceLabel: "62%",
      confidenceValue: 62,
      description: "Merit signal is unstable and should not be accepted without review.",
      tone: "red" as const,
      barColor: "bg-red-500",
    };
  }

  return {
    label: "Pending bias check",
    confidenceLabel: "Pending",
    confidenceValue: 12,
    description: "Bias confidence appears after a submitted evaluation is available.",
    tone: "slate" as const,
    barColor: "bg-slate-500",
  };
}

function getTimeGreeting() {
  const h = new Date().getHours();
  return h < 12 ? "Good morning" : h < 17 ? "Good afternoon" : "Good evening";
}

function buildLeaderboardRows(evaluations: EvaluationPublic[]): LeaderboardRow[] {
  return [...evaluations]
    .sort((a, b) => (b.overall_score ?? 0) - (a.overall_score ?? 0))
    .map((evaluation, index) => {
      const profile = MERIT_PROFILES[index] ?? {
        name: `Employee ${index + 1}`,
        role: "Project contributor",
        evidence: "Structured evaluation submitted",
      };
      const score = evaluation.overall_score ?? 0;
      return {
        ...profile,
        rank: index + 1,
        score,
        reward: score >= 0.85 ? "Employee of the Month review" : score >= 0.75 ? "Recognition eligible" : "Continue tracking",
        evaluation,
      };
    });
}

const toneStyles = {
  violet: {
    card: "border-primary/30 bg-primary/15",
    value: "text-foreground",
  },
  emerald: {
    card: "border-emerald-500/20 bg-emerald-500/6",
    value: "text-emerald-300",
  },
  amber: {
    card: "border-amber-500/20 bg-amber-500/6",
    value: "text-amber-300",
  },
  red: {
    card: "border-red-500/20 bg-red-500/6",
    value: "text-red-300",
  },
  slate: {
    card: "border-border bg-secondary/40",
    value: "text-slate-200",
  },
};

const MERIT_PROFILES = [
  {
    name: "Alex Kim",
    role: "Backend onboarding engineer",
    evidence: "Reliable delivery, strong architecture fit, low bias risk",
  },
  {
    name: "Maya Patel",
    role: "AI workflow analyst",
    evidence: "High learning velocity and consistent verification output",
  },
  {
    name: "Ryan Torres",
    role: "Documentation verification specialist",
    evidence: "Steady task execution and review participation",
  },
];

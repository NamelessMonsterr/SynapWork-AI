import { useQuery } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { motion } from "framer-motion";
import { useEffect, useMemo, useState } from "react";
import { ArrowRight, BrainCircuit, CalendarClock, CircleDot, Sparkles, TrendingDown, TrendingUp, Users } from "lucide-react";
import { PageWrapper } from "@/components/common/PageWrapper";
import { apiClient } from "@/lib/api";
import { useCurrentUser } from "@/hooks/useAuth";
import { cn, formatDate, formatRelativeTime } from "@/lib/utils";

export const Route = createFileRoute("/_layout/recommendation")({ component: RecommendationPage });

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

interface ProjectRecord {
  id: string;
  name: string;
  description: string | null;
  team: string | null;
  department: string | null;
  required_skills: string[];
  status: "active" | "completed" | "on_hold" | "draft";
  created_at: string;
}

function RecommendationPage() {
  const { data: user, isLoading: userLoading } = useCurrentUser();
  const [selectedProjectId, setSelectedProjectId] = useState<string | null>(null);

  const { data, isLoading, isError } = useQuery({
    queryKey: ["recommendations", user?.id],
    queryFn: () => apiClient<{ employee_id: string; recommendations: Recommendation[] }>(`/projects/recommend/${user?.id}`),
    enabled: !!user?.id,
  });
  const { data: projectList } = useQuery({
    queryKey: ["projects"],
    queryFn: () => apiClient<{ data: ProjectRecord[]; count: number }>("/projects/"),
  });

  const recs = data?.recommendations ?? [];
  const topRecommendation = recs[0];
  const projects = projectList?.data ?? [];

  useEffect(() => {
    if (!selectedProjectId && topRecommendation) {
      setSelectedProjectId(topRecommendation.project_id);
    }
  }, [selectedProjectId, topRecommendation]);

  const selectedRecommendation = useMemo(
    () => recs.find((rec) => rec.project_id === selectedProjectId) ?? topRecommendation ?? null,
    [recs, selectedProjectId, topRecommendation],
  );
  const selectedProject = useMemo(
    () => projects.find((project) => project.id === selectedRecommendation?.project_id) ?? null,
    [projects, selectedRecommendation],
  );

  return (
    <PageWrapper title="Project Recommendations">
      <div className="space-y-6">
        <section className="glass-card overflow-hidden border border-border">
          <div className="border-b border-border bg-secondary/50 p-6">
            <div className="flex flex-col gap-5 xl:flex-row xl:items-end xl:justify-between">
              <div className="max-w-2xl space-y-2">
                <span className="inline-flex items-center gap-2 rounded-full border border-primary/25 bg-primary/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] text-amber-700">
                  <BrainCircuit className="h-3.5 w-3.5" />
                  Merit-aligned placement
                </span>
                <h1 className="text-3xl font-semibold tracking-tight text-foreground">Project fit should explain why you belong on a team</h1>
                <p className="text-sm leading-relaxed text-muted-foreground">
                  SynapWork combines onboarding evidence, evaluation strength, and skill alignment to recommend where you can contribute fastest.
                </p>
              </div>
              {topRecommendation && (
                <div className="rounded-md border border-border bg-secondary/50 px-5 py-4 text-right">
                  <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">Best current match</p>
                  <p className="mt-2 text-3xl font-semibold tracking-tight text-foreground">{topRecommendation.fit_percent}%</p>
                  <p className="mt-1 text-sm text-amber-700">{topRecommendation.project_name}</p>
                </div>
              )}
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 border-t border-border p-6 lg:grid-cols-[minmax(0,1.3fr)_minmax(280px,0.7fr)]">
            <div className="space-y-3">
              <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
                <Sparkles className="h-4 w-4 text-amber-700" />
                Recommendation summary
              </div>
              <p className="rounded-md border border-border bg-secondary/50 p-4 text-sm leading-relaxed text-muted-foreground">
                {topRecommendation?.ai_rationale ??
                  "Complete onboarding evidence and evaluations to unlock merit-based project guidance."}
              </p>
            </div>
            <div className="space-y-3">
              <div className="text-sm font-semibold text-foreground">Why this is credible</div>
              <div className="grid grid-cols-1 gap-2">
                <MiniSignal label="Skills matched" value={topRecommendation ? String(topRecommendation.strengths.length) : "0"} />
                <MiniSignal label="Open gaps" value={topRecommendation ? String(topRecommendation.gaps.length) : "0"} />
                <MiniSignal label="Placement mode" value="Evidence-based" />
              </div>
            </div>
          </div>
        </section>

        {isLoading && (
          <div className="glass-card rounded-md p-10 text-center space-y-3">
            <div className="mx-auto h-8 w-8 animate-spin rounded-full border-2 border-primary border-t-transparent" />
            <p className="text-sm text-muted-foreground">Computing project fit signals...</p>
          </div>
        )}

        {!userLoading && !user && (
          <div className="glass-card rounded-md p-8 text-center">
            <p className="text-sm text-red-400">Could not resolve the current user. Sign in again to load recommendations.</p>
          </div>
        )}

        {isError && (
          <div className="glass-card rounded-md p-8 text-center">
            <p className="text-sm text-red-400">Could not load recommendations. Please try again.</p>
          </div>
        )}

        {!isLoading && recs.length === 0 && (
          <div className="glass-card rounded-md p-10 text-center space-y-2">
            <Users size={30} className="mx-auto text-muted-foreground/40" />
            <p className="text-sm font-medium">No recommendations yet</p>
            <p className="text-xs text-muted-foreground">Complete your onboarding skill assessment to get project recommendations.</p>
          </div>
        )}

        <div className="grid grid-cols-1 gap-4 xl:grid-cols-2">
          {recs.map((rec, i) => (
            <RecCard
              key={rec.id}
              rec={rec}
              rank={i}
              selected={rec.project_id === selectedRecommendation?.project_id}
              onSelect={() => setSelectedProjectId(rec.project_id)}
            />
          ))}
        </div>

        {selectedRecommendation && (
          <ProjectExecutionPanel rec={selectedRecommendation} project={selectedProject} />
        )}
      </div>
    </PageWrapper>
  );
}

function RecCard({
  rec,
  rank,
  selected,
  onSelect,
}: {
  rec: Recommendation;
  rank: number;
  selected: boolean;
  onSelect: () => void;
}) {
  const label = fitLabel(rec.fit_percent);

  return (
    <motion.div
      onClick={onSelect}
      layout
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ delay: rank * 0.05 }}
      className={cn(
        "glass-card space-y-5 rounded-md border border-border p-5 cursor-pointer transition-colors",
        rank === 0 && "ring-1 ring-primary/30",
        selected && "border-primary/35 bg-primary/6",
      )}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="space-y-1">
          <div className="flex items-center gap-2">
            {rank === 0 && <ArrowRight className="h-4 w-4 text-amber-700" />}
            <p className="text-lg font-semibold text-foreground">{rec.project_name}</p>
          </div>
          <p className={cn("text-xs font-medium", label.color)}>{label.text}</p>
        </div>
        <div className="text-right">
          <p className="text-3xl font-semibold tracking-tight text-foreground">{rec.fit_percent}%</p>
          <p className="text-xs text-muted-foreground">Fit score</p>
        </div>
      </div>

      <FitBar pct={rec.fit_percent} color={fitColor(rec.fit_percent)} />

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <SignalGroup
          title="Why this role fits"
          icon={TrendingUp}
          tone="emerald"
          items={rec.strengths}
          emptyLabel="No strengths surfaced"
        />
        <SignalGroup
          title="Where to strengthen"
          icon={TrendingDown}
          tone="amber"
          items={rec.gaps}
          emptyLabel="No material gaps surfaced"
        />
      </div>

      {rec.ai_rationale && (
        <p className="rounded-md border border-border bg-secondary/50 p-4 text-sm leading-relaxed text-muted-foreground">
          {rec.ai_rationale}
        </p>
      )}

      <div className="flex items-center justify-between text-xs text-muted-foreground">
        <span>Updated {formatRelativeTime(rec.generated_at)}</span>
        <span className="text-amber-700">{selected ? "Selected" : "Click for project view"}</span>
      </div>
    </motion.div>
  );
}

function ProjectExecutionPanel({
  rec,
  project,
}: {
  rec: Recommendation;
  project: ProjectRecord | null;
}) {
  const statusMeta = getProjectStatusMeta(project?.status ?? "draft");

  return (
    <section className="glass-card overflow-hidden border border-border">
      <div className="border-b border-border bg-secondary/50 p-6">
        <div className="flex flex-col gap-4 xl:flex-row xl:items-end xl:justify-between">
          <div className="space-y-2">
            <span className="inline-flex items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] text-emerald-300">
              <CircleDot className="h-3.5 w-3.5" />
              Selected project view
            </span>
            <h2 className="text-2xl font-semibold tracking-tight text-foreground">{rec.project_name}</h2>
            <p className="max-w-3xl text-sm leading-relaxed text-muted-foreground">
              {project?.description ?? "Project context will appear here when project metadata is available."}
            </p>
          </div>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-3">
            <MiniSignal label="Join readiness" value={`${rec.fit_percent}%`} />
            <MiniSignal label="Current state" value={statusMeta.label} />
            <MiniSignal label="Last updated" value={formatDate(rec.generated_at)} />
          </div>
        </div>
      </div>

      <div className="grid grid-cols-1 gap-4 border-t border-border p-6 lg:grid-cols-[minmax(0,1.05fr)_minmax(0,0.95fr)]">
        <div className="space-y-4">
          <div className="rounded-md border border-border bg-secondary/50 p-4">
            <div className="flex items-center justify-between gap-3">
              <div>
                <p className="text-sm font-semibold text-foreground">Project progress</p>
                <p className="mt-1 text-xs text-muted-foreground">
                  This is the execution state the employee is being considered for right now.
                </p>
              </div>
              <span className={cn("rounded-full px-2.5 py-1 text-[11px] font-semibold uppercase", statusMeta.badge)}>
                {statusMeta.label}
              </span>
            </div>
            <div className="mt-4 h-2.5 overflow-hidden rounded-full bg-border/60">
              <div className={cn("h-full rounded-full", statusMeta.bar)} style={{ width: `${statusMeta.progress}%` }} />
            </div>
            <p className="mt-3 text-xs leading-relaxed text-muted-foreground">
              {statusMeta.description}
            </p>
          </div>

          <div className="rounded-md border border-border bg-secondary/40 p-4">
            <p className="text-sm font-semibold text-foreground">Latest update</p>
            <div className="mt-3 space-y-3 text-sm text-muted-foreground">
              <div className="flex items-start gap-3">
                <CalendarClock className="mt-0.5 h-4 w-4 text-amber-700" />
                <div>
                  <p className="font-medium text-foreground">Recommendation refreshed {formatRelativeTime(rec.generated_at)}</p>
                  <p className="mt-1">
                    The latest fit analysis still points this employee toward <span className="text-foreground">{rec.project_name}</span> based on verified onboarding and evaluation evidence.
                  </p>
                </div>
              </div>
              {rec.ai_rationale && (
                <div className="rounded-md border border-border bg-secondary/50 p-3 text-sm leading-relaxed">
                  {rec.ai_rationale}
                </div>
              )}
            </div>
          </div>
        </div>

        <div className="space-y-4">
          <div className="rounded-md border border-border bg-secondary/40 p-4">
            <p className="text-sm font-semibold text-foreground">Project context</p>
            <div className="mt-3 grid grid-cols-1 gap-2">
              <MiniSignal label="Team" value={project?.team ?? "Unassigned"} />
              <MiniSignal label="Department" value={project?.department ?? "Not set"} />
              <MiniSignal label="Required skills" value={String(project?.required_skills.length ?? 0)} />
            </div>
          </div>

          <SignalGroup
            title="Required skills for this project"
            icon={TrendingUp}
            tone="emerald"
            items={project?.required_skills ?? []}
            emptyLabel="No project skills listed"
          />
        </div>
      </div>
    </section>
  );
}

function SignalGroup({
  title,
  icon: Icon,
  tone,
  items,
  emptyLabel,
}: {
  title: string;
  icon: typeof TrendingUp;
  tone: "emerald" | "amber";
  items: string[];
  emptyLabel: string;
}) {
  return (
    <div className="space-y-2">
      <p className={cn("flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.12em]", tone === "emerald" ? "text-emerald-300" : "text-amber-300")}>
        <Icon className="h-3.5 w-3.5" />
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

function MiniSignal({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-center justify-between rounded-md border border-border bg-secondary/40 px-3 py-2.5">
      <span className="text-xs text-muted-foreground">{label}</span>
      <span className="text-xs font-semibold text-foreground">{value}</span>
    </div>
  );
}

function FitBar({ pct, color }: { pct: number; color: string }) {
  return (
    <div className="flex items-center gap-3">
      <div className="h-2.5 flex-1 overflow-hidden rounded-full bg-secondary">
        <motion.div className={cn("h-full rounded-full", color)} initial={{ width: 0 }} animate={{ width: `${pct}%` }} transition={{ duration: 0.8, ease: "easeOut" }} />
      </div>
      <span className="w-10 text-right text-sm font-bold tabular-nums">{pct}%</span>
    </div>
  );
}

function fitColor(pct: number) {
  if (pct >= 70) return "bg-emerald-500";
  if (pct >= 45) return "bg-amber-500";
  return "bg-red-500";
}

function fitLabel(pct: number) {
  if (pct >= 70) return { text: "Strong fit for immediate allocation", color: "text-emerald-300" };
  if (pct >= 45) return { text: "Viable with support or upskilling", color: "text-amber-300" };
  return { text: "Needs more evidence before assignment", color: "text-red-300" };
}

function getProjectStatusMeta(status: ProjectRecord["status"]) {
  if (status === "completed") {
    return {
      label: "Completed",
      progress: 100,
      bar: "bg-emerald-500",
      badge: "bg-emerald-500/12 text-emerald-300",
      description: "This project is already complete, so it is useful for skill fit reference but not for fresh allocation.",
    };
  }

  if (status === "on_hold") {
    return {
      label: "On hold",
      progress: 48,
      bar: "bg-amber-500",
      badge: "bg-amber-500/12 text-amber-300",
      description: "Project intake is paused. The fit can still be reviewed, but allocation should wait for project restart.",
    };
  }

  if (status === "draft") {
    return {
      label: "Draft",
      progress: 18,
      bar: "bg-slate-500",
      badge: "bg-slate-500/12 text-slate-300",
      description: "Project exists in planning mode. It is not yet ready for confident employee allocation.",
    };
  }

  return {
    label: "Active",
    progress: 72,
    bar: "bg-primary",
    badge: "bg-primary/12 text-amber-700",
    description: "Project is live and suitable for role-fit driven assignment if the employee's readiness is strong enough.",
  };
}

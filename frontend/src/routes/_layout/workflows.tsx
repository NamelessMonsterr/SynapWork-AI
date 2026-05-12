import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { useMemo, useState } from "react";
import { api } from "@/lib/api";
import { cn } from "@/lib/utils";
import { useCurrentUser } from "@/hooks/useAuth";
import {
  AlertCircle,
  CheckCircle2,
  Circle,
  Clock,
  GitBranch,
  Layers3,
  Loader2,
  PlayCircle,
  ShieldCheck,
  Sparkles,
} from "lucide-react";

export const Route = createFileRoute("/_layout/workflows")({ component: WorkflowsPage });

type TaskStatus = "todo" | "in_progress" | "in_review" | "done" | "blocked";
type TaskPriority = "low" | "medium" | "high" | "critical";

interface Task {
  id: string;
  title: string;
  status: TaskStatus;
  priority: TaskPriority;
  assignee_id: string | null;
}

interface Workflow {
  id: string;
  title: string;
  description: string | null;
  status: string;
  task_count: number;
  completed_task_count: number;
}

const COLUMNS: { key: TaskStatus; label: string; color: string }[] = [
  { key: "todo", label: "To Do", color: "border-t-slate-400" },
  { key: "in_progress", label: "In Progress", color: "border-t-[#38bdf8]" },
  { key: "in_review", label: "In Review", color: "border-t-amber-500" },
  { key: "done", label: "Done", color: "border-t-emerald-500" },
  { key: "blocked", label: "Blocked", color: "border-t-red-500" },
];

const PRIORITY_COLORS: Record<TaskPriority, string> = {
  low: "bg-slate-100 text-slate-600 dark:bg-slate-800 dark:text-slate-400",
  medium: "bg-amber-50 text-amber-700 dark:bg-amber-950 dark:text-amber-400",
  high: "bg-orange-50 text-orange-700 dark:bg-orange-950 dark:text-orange-400",
  critical: "bg-red-50 text-red-700 dark:bg-red-950 dark:text-red-400",
};

function WorkflowsPage() {
  const { data: currentUser } = useCurrentUser();
  const isHrView = currentUser?.role === "admin" || currentUser?.role === "manager";
  const { data: workflowResponse, isLoading: wfLoading } = useQuery({
    queryKey: ["workflows"],
    queryFn: () => api.get<{ data: Workflow[]; count: number }>("/api/v1/workflows/"),
  });
  const workflows = workflowResponse?.data ?? [];

  const [selectedWf, setSelectedWf] = useState<string | null>(null);
  const activeWfId = selectedWf ?? workflows[0]?.id ?? null;
  const activeWorkflow = workflows.find((wf) => wf.id === activeWfId) ?? null;

  const { data: tasks = [], isLoading: taskLoading } = useQuery({
    queryKey: ["tasks", activeWfId],
    queryFn: () => activeWfId ? api.get<Task[]>(`/api/v1/workflows/${activeWfId}/tasks`) : Promise.resolve([]),
    enabled: !!activeWfId,
  });

  const tasksByStatus = useMemo(() => COLUMNS.reduce((acc, col) => {
    acc[col.key] = tasks.filter((t) => t.status === col.key);
    return acc;
  }, {} as Record<TaskStatus, Task[]>), [tasks]);

  const blockedCount = tasks.filter((task) => task.status === "blocked").length;
  const criticalCount = tasks.filter((task) => task.priority === "critical").length;
  const completionPercent = activeWorkflow?.task_count
    ? Math.round((activeWorkflow.completed_task_count / activeWorkflow.task_count) * 100)
    : 0;

  return (
    <div className="space-y-6">
      <section className="glass-card overflow-hidden border border-border">
        <div className="border-b border-border bg-secondary/50 p-6">
          <div className="flex flex-col gap-5 xl:flex-row xl:items-end xl:justify-between">
            <div className="max-w-2xl space-y-2">
              <span className="inline-flex items-center gap-2 rounded-full border border-[#38bdf8]/20 bg-[#38bdf8]/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] text-[#7dd3fc]">
                <Layers3 className="h-3.5 w-3.5" />
                Workflow intelligence
              </span>
              <h1 className="text-3xl font-semibold tracking-tight text-foreground">
                {isHrView ? "Project workflows show what HR can inspect after assignment" : "Your assigned project workflows and next tasks"}
              </h1>
              <p className="text-sm leading-relaxed text-muted-foreground">
                {isHrView
                  ? "Each workflow belongs to a project execution lane. HR can see the active project, assigned tasks, review pressure, blockers, and completion evidence without watching private behavior."
                  : "Each workflow belongs to a project you are joining. Use this page to see assigned work, review status, blockers, and what is already complete."}
              </p>
            </div>
            <div className="grid grid-cols-3 gap-3">
              <HeroStat label="Completion" value={activeWorkflow ? `${completionPercent}%` : "-"} />
              <HeroStat label="Blocked" value={String(blockedCount)} />
              <HeroStat label="Critical" value={String(criticalCount)} />
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 gap-4 border-t border-border p-6 lg:grid-cols-3">
          <WorkflowSignal
            icon={PlayCircle}
            title={isHrView ? "Project execution lane" : "Current project lane"}
            detail={activeWorkflow?.title ?? "No active workflow selected"}
          />
          <WorkflowSignal
            icon={ShieldCheck}
            title="Review pressure"
            detail={`${tasksByStatus.in_review?.length ?? 0} tasks waiting for review`}
          />
          <WorkflowSignal
            icon={Sparkles}
            title={isHrView ? "HR inspection purpose" : "Why this matters"}
            detail={isHrView
              ? "Workflows connect project work to onboarding readiness, merit evidence, and role-fit decisions."
              : "Your workflow progress helps the company understand project readiness and where support is needed."}
          />
        </div>
      </section>

      <div className="flex gap-3 overflow-x-auto pb-1">
        {wfLoading ? <div className="h-10 w-48 rounded-lg skeleton" /> : workflows.map((wf) => {
          const pct = wf.task_count ? Math.round((wf.completed_task_count / wf.task_count) * 100) : 0;
          return (
            <button
              key={wf.id}
              onClick={() => setSelectedWf(wf.id)}
              className={cn(
                "min-w-[240px] rounded-md border p-4 text-left transition-all",
                activeWfId === wf.id
                  ? "border-[#38bdf8]/35 bg-[#38bdf8]/8 shadow-[0_0_0_1px_rgba(56,189,248,0.12)]"
                  : "border-border bg-secondary/40 hover:border-[#38bdf8]/20",
              )}
            >
              <div className="flex items-start justify-between gap-3">
                <div className="space-y-1">
                  <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
                    <GitBranch className="h-4 w-4 text-[#7dd3fc]" />
                    {wf.title}
                  </div>
                  <p className="line-clamp-2 text-xs text-muted-foreground">{wf.description ?? "Workflow execution track"}</p>
                </div>
                <span className="rounded-full bg-secondary/50 px-2 py-1 text-[11px] font-semibold text-muted-foreground">
                  {pct}%
                </span>
              </div>
            </button>
          );
        })}
      </div>

      {wfLoading ? null : workflows.length === 0 ? (
        <div className="glass-card p-10 text-center space-y-2">
          <GitBranch className="mx-auto h-8 w-8 text-muted-foreground/40" />
          <p className="text-sm font-medium">No project workflows assigned yet</p>
          <p className="text-xs text-muted-foreground">
            {isHrView
              ? "HR creates project workflows first, then assigns role-specific tasks so progress can be reviewed from the project context."
              : "Your project tasks will appear here after HR or your manager assigns a workflow."}
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-4 xl:grid-cols-5">
          {COLUMNS.map((col) => (
            <div key={col.key} className="min-w-0">
              <div className={cn("glass-card overflow-hidden border-t-2", col.color)}>
                <div className="flex items-center justify-between border-b border-border/50 px-4 py-3">
                  <span className="text-sm font-semibold">{col.label}</span>
                  <span className="rounded-full bg-muted px-2 py-0.5 text-xs font-medium text-muted-foreground">
                    {tasksByStatus[col.key]?.length ?? 0}
                  </span>
                </div>
                <div className="space-y-2 p-3 min-h-[320px]">
                  {taskLoading ? [1, 2].map((i) => <div key={i} className="h-24 rounded-lg skeleton" />) :
                    tasksByStatus[col.key]?.map((task) => (
                      <TaskCard key={task.id} task={task} />
                    ))}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

function TaskCard({ task }: { task: Task }) {
  return (
    <div className="rounded-md border border-border bg-card p-3 transition-all hover:border-primary/30 hover:shadow-sm">
      <p className="text-sm font-medium leading-snug text-foreground">{task.title}</p>
      <div className="mt-3 flex items-center gap-2">
        <span className={cn("rounded px-1.5 py-0.5 text-[10px] font-semibold uppercase tracking-wide", PRIORITY_COLORS[task.priority])}>
          {task.priority}
        </span>
        <StatusIcon status={task.status} />
      </div>
    </div>
  );
}

function StatusIcon({ status }: { status: TaskStatus }) {
  if (status === "done") return <CheckCircle2 className="ml-auto h-3.5 w-3.5 text-emerald-400" />;
  if (status === "blocked") return <AlertCircle className="ml-auto h-3.5 w-3.5 text-red-400" />;
  if (status === "in_progress") return <Loader2 className="ml-auto h-3.5 w-3.5 animate-spin text-[#38bdf8]" />;
  if (status === "in_review") return <Clock className="ml-auto h-3.5 w-3.5 text-amber-700" />;
  return <Circle className="ml-auto h-3.5 w-3.5 text-muted-foreground" />;
}

function HeroStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-border bg-secondary/50 px-4 py-3 text-right">
      <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">{label}</p>
      <p className="mt-2 text-2xl font-semibold tracking-tight text-foreground">{value}</p>
    </div>
  );
}

function WorkflowSignal({ icon: Icon, title, detail }: { icon: typeof PlayCircle; title: string; detail: string }) {
  return (
    <div className="rounded-md border border-border bg-secondary/40 p-4">
      <div className="flex items-center gap-2 text-sm font-semibold text-foreground">
        <Icon className="h-4 w-4 text-[#7dd3fc]" />
        {title}
      </div>
      <p className="mt-2 text-xs leading-relaxed text-muted-foreground">{detail}</p>
    </div>
  );
}

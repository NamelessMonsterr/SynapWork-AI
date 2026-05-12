import { createFileRoute } from "@tanstack/react-router";
import { useQuery } from "@tanstack/react-query";
import { motion } from "framer-motion";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from "recharts";
import { api } from "@/lib/api";
import { PrivacyBadge, PrivacyPanel } from "@/components/analytics/PrivacyBadge";
import { VelocityChart } from "@/components/analytics/VelocityChart";
import { ErrorState } from "@/components/common/ErrorState";
import { StaggerContainer, StaggerItem } from "@/components/common/PageWrapper";
import { RoleGate } from "@/components/common/RoleGate";
import { useState } from "react";
import { Eye, EyeOff, Info } from "lucide-react";

export const Route = createFileRoute("/_layout/analytics/")({
  component: () => (
    <RoleGate allowed={["admin", "manager"]}>
      <AnalyticsPage />
    </RoleGate>
  ),
});

const SCORE_COLORS = ["#d64545", "#f59e0b", "#3b82f6", "#3ba55d", "#f7c948"];

function AnalyticsPage() {
  const [privacyDemo, setPrivacyDemo] = useState(false);
  const [showPanel, setShowPanel] = useState(false);

  const { data: summary, isError, refetch } = useQuery({
    queryKey: ["analytics-summary"],
    queryFn: () => api.get<any>("/api/v1/analytics/summary"),
  });
  const { data: trend = [] } = useQuery({
    queryKey: ["velocity-trend"],
    queryFn: () => api.get<any[]>("/api/v1/analytics/velocity-trend"),
  });
  const { data: dist = [] } = useQuery({
    queryKey: ["eval-dist"],
    queryFn: () => api.get<{ range: string; count: number }[]>("/api/v1/analytics/eval-distribution"),
  });

  const privacy = summary?.privacy;

  return (
    <div className="space-y-6">
      {/* Header */}
      <motion.div className="section-header" initial={{ opacity: 0, y: -8 }} animate={{ opacity: 1, y: 0 }}>
        <div>
          <h1 className="section-title">Workforce Analytics</h1>
          <p className="section-subtitle">Aggregated, privacy-safe team intelligence</p>
        </div>
        <div className="flex items-center gap-2">
          {privacy && (
            <PrivacyBadge
              cohortSize={privacy.cohort_size}
              minCohort={privacy.min_cohort_required}
              suppressed={privacy.is_suppressed}
            />
          )}
          <button
            onClick={() => setShowPanel(v => !v)}
            className="w-8 h-8 rounded-lg border flex items-center justify-center text-muted-foreground hover:text-foreground hover:bg-accent transition-colors"
            title="Privacy information"
          >
            <Info className="w-4 h-4" />
          </button>
        </div>
      </motion.div>

      {isError && <ErrorState title="Analytics unavailable" message="The backend server may not be running." onRetry={() => refetch()} />}

      {/* Privacy explainer panel — toggled by info button */}
      {showPanel && (
        <motion.div initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: "auto" }}
          exit={{ opacity: 0, height: 0 }} transition={{ duration: 0.25 }}>
          <PrivacyPanel />
        </motion.div>
      )}

      {/* Privacy Boundary Demo Banner */}
      <motion.div
        className="glass-card p-5 border border-primary/20"
        initial={{ opacity: 0, y: 10 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.1 }}
      >
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <motion.span
              className="w-2.5 h-2.5 rounded-full bg-primary"
              animate={{ scale: [1, 1.3, 1] }}
              transition={{ duration: 2, repeat: Infinity }}
            />
            <p className="text-sm font-semibold">Live Privacy Boundary Demo</p>
          </div>
          <button
            onClick={() => setPrivacyDemo(v => !v)}
            className={`flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-medium transition-all border ${privacyDemo
              ? "bg-amber-50 text-amber-700 border-amber-200 dark:bg-amber-950 dark:text-amber-400 dark:border-amber-800"
              : "bg-primary/10 text-amber-700 border-primary/20 hover:bg-primary/20"
              }`}
          >
            {privacyDemo
              ? <><EyeOff className="w-3.5 h-3.5" /> Hide suppression response</>
              : <><Eye className="w-3.5 h-3.5" /> Simulate individual access</>
            }
          </button>
        </div>

        <p className="text-xs text-muted-foreground mb-3">
          {privacyDemo
            ? "⚠️ Individual-level data was requested. Cohort size (4) falls below the minimum threshold (5). The API rejects this at the query layer — not the UI layer."
            : "✅ Viewing team-aggregated metrics. Individual activity is never stored or surfaced, regardless of permission level."
          }
        </p>

        {privacyDemo && (
          <motion.div
            initial={{ opacity: 0, y: 6 }} animate={{ opacity: 1, y: 0 }}
            className="rounded-lg bg-[#0f0f0f] border border-border p-4 font-mono text-xs text-green-400 space-y-1"
          >
            <p className="text-muted-foreground/60">$ GET /api/v1/analytics/individual/user-id</p>
            <p className="text-amber-400">→ HTTP 403 Forbidden</p>
            <p>{`{`}</p>
            <p>&nbsp;&nbsp;<span className="text-blue-400">"detail"</span>: <span className="text-green-300">"Cohort size (4) below minimum threshold (5). Request suppressed."</span>,</p>
            <p>&nbsp;&nbsp;<span className="text-blue-400">"privacy_policy"</span>: <span className="text-green-300">"ANALYTICS_MIN_COHORT_ENFORCED"</span></p>
            <p>{`}`}</p>
          </motion.div>
        )}
      </motion.div>

      {/* Charts */}
      <StaggerContainer className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <StaggerItem>
          <div className="glass-card p-6">
            <h2 className="text-base font-semibold mb-1">Team Velocity — 30 days</h2>
            <p className="text-xs text-muted-foreground mb-4">Tasks completed per day (team aggregate)</p>
            <VelocityChart data={trend} loading={trend.length === 0} />
          </div>
        </StaggerItem>

        <StaggerItem>
          <div className="glass-card p-6">
            <h2 className="text-base font-semibold mb-1">Evaluation Score Distribution</h2>
            <p className="text-xs text-muted-foreground mb-4">How submitted scores are distributed</p>
            {dist.length === 0 ? (
              <div className="h-48 flex items-center justify-center text-sm text-muted-foreground">
                No evaluations submitted yet
              </div>
            ) : (
              <ResponsiveContainer width="100%" height={192}>
                <BarChart data={dist} margin={{ left: -20, right: 8, top: 4, bottom: 0 }}>
                  <CartesianGrid strokeDasharray="3 3" vertical={false} />
                  <XAxis dataKey="range" tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }} tickLine={false} axisLine={false} />
                  <YAxis tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }} tickLine={false} axisLine={false} allowDecimals={false} />
                  <Tooltip content={({ active, payload, label }) =>
                    active && payload?.length ? (
                      <div className="glass-card p-2 text-xs shadow-lg">
                        <p className="font-semibold">{label}</p>
                        <p className="text-amber-700">{payload[0]?.value} evaluations</p>
                      </div>
                    ) : null
                  } />
                  <Bar dataKey="count" radius={[4, 4, 0, 0]} maxBarSize={48}>
                    {dist.map((_: any, i: number) => <Cell key={i} fill={SCORE_COLORS[i % SCORE_COLORS.length]} />)}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </StaggerItem>
      </StaggerContainer>

      {/* Summary stat strip */}
      {summary && (
        <motion.div
          className="grid grid-cols-2 gap-4 lg:grid-cols-4"
          initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }} transition={{ delay: 0.35 }}
        >
          {[
            { label: "Completion Rate", value: `${((summary.completion_rate ?? 0) * 100).toFixed(0)}%`, color: "#10b981" },
            { label: "Avg Eval Score",  value: `${((summary.avg_eval_score ?? 0) * 100).toFixed(0)}%`, color: "#f7c948" },
            { label: "Blocked Tasks",   value: summary.blocked_tasks,  color: "#f59e0b" },
            { label: "High Bias Evals", value: summary.bias_high_count, color: "#ef4444" },
          ].map(s => (
            <div key={s.label} className="glass-card p-4 card-hover">
              <p className="text-xs text-muted-foreground">{s.label}</p>
              <p className="text-2xl font-black mt-1 tabular-nums" style={{ color: s.color }}>{s.value}</p>
            </div>
          ))}
        </motion.div>
      )}
    </div>
  );
}

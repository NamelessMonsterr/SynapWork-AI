/**
 * components/common/MetricCardShell.tsx
 * ───────────────────────────────────────
 * KPI metric card used on the Dashboard.
 * Shows skeleton when loading=true.
 * Phase 2: wire value and delta from real API data.
 */

import type { LucideIcon } from "lucide-react";
import { TrendingDown, TrendingUp } from "lucide-react";
import { cn } from "@/lib/utils";

interface MetricCardShellProps {
  title: string;
  value: string | number;
  delta: number | null;
  icon: LucideIcon;
  color: string;
  loading?: boolean;
}

export function MetricCardShell({
  title,
  value,
  delta,
  icon: Icon,
  color,
  loading = false,
}: MetricCardShellProps) {
  return (
    <div className="glass-card p-5 flex flex-col gap-3 animate-fade-in">
      <div className="flex items-center justify-between">
        <p className="text-sm font-medium text-muted-foreground">{title}</p>
        <div
          className={cn(
            "w-8 h-8 rounded-lg flex items-center justify-center",
            "bg-current/10"
          )}
          style={{ color: color.replace("text-", "") }}
        >
          <Icon className={cn("w-4 h-4", color)} />
        </div>
      </div>

      {loading ? (
        <>
          <div className="h-8 w-20 skeleton rounded" />
          <div className="h-3 w-24 skeleton rounded" />
        </>
      ) : (
        <>
          <p className="text-3xl font-bold tracking-tight text-foreground">
            {value}
          </p>
          {delta !== null && (
            <div
              className={cn(
                "flex items-center gap-1 text-xs font-medium",
                delta >= 0 ? "text-emerald-600 dark:text-emerald-400" : "text-destructive"
              )}
            >
              {delta >= 0 ? (
                <TrendingUp className="w-3 h-3" />
              ) : (
                <TrendingDown className="w-3 h-3" />
              )}
              <span>
                {delta >= 0 ? "+" : ""}
                {delta.toFixed(1)}% vs last period
              </span>
            </div>
          )}
        </>
      )}
    </div>
  );
}

import type { LucideIcon } from "lucide-react";

interface MetricCardProps {
  title: string; value: string; subtext?: string;
  icon: LucideIcon; color: string; loading?: boolean;
}

export function MetricCard({ title, value, subtext, icon: Icon, color, loading }: MetricCardProps) {
  return (
    <div className="glass-card p-5 space-y-3">
      <div className="flex items-center justify-between">
        <p className="text-sm font-medium text-muted-foreground">{title}</p>
        <div className="w-8 h-8 rounded-lg flex items-center justify-center" style={{ backgroundColor: `${color}15` }}>
          <Icon className="w-4 h-4" style={{ color }} />
        </div>
      </div>
      {loading ? (
        <>
          <div className="h-8 w-20 skeleton rounded" />
          <div className="h-3 w-24 skeleton rounded" />
        </>
      ) : (
        <>
          <p className="text-3xl font-black tracking-tight" style={{ color }}>{value}</p>
          {subtext && <p className="text-xs text-muted-foreground">{subtext}</p>}
        </>
      )}
    </div>
  );
}

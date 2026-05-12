import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";

interface TrendPoint { date: string; velocity: number; completed: number; }

export function VelocityChart({ data, loading }: { data: TrendPoint[]; loading?: boolean }) {
  if (loading) return <div className="h-48 skeleton rounded-lg" />;
  if (data.length === 0) {
    return (
      <div className="flex h-48 items-center justify-center rounded-sm border border-border bg-secondary/50 text-sm text-muted-foreground">
        Aggregated velocity is available to HR and managers only.
      </div>
    );
  }
  return (
    <ResponsiveContainer width="100%" height={192}>
      <AreaChart data={data} margin={{ left: -20, right: 8, top: 4, bottom: 0 }}>
        <defs>
          <linearGradient id="velocityGrad" x1="0" y1="0" x2="0" y2="1">
            <stop offset="5%" stopColor="#f7c948" stopOpacity={0.35} />
            <stop offset="95%" stopColor="#f7c948" stopOpacity={0} />
          </linearGradient>
        </defs>
        <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
        <XAxis dataKey="date" tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }} tickLine={false} axisLine={false}
          interval={Math.floor(data.length / 6)} />
        <YAxis tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }} tickLine={false} axisLine={false} />
        <Tooltip
          content={({ active, payload, label }) => {
            if (!active || !payload?.length) return null;
            return (
              <div className="glass-card p-2 text-xs shadow-lg space-y-1">
                <p className="font-semibold">{label}</p>
                <p className="text-amber-700">Velocity: <span className="font-bold">{payload[0]?.value}</span></p>
              </div>
            );
          }}
        />
        <Area type="monotone" dataKey="velocity" stroke="#b7791f" strokeWidth={2} fill="url(#velocityGrad)" dot={false} activeDot={{ r: 4, fill: "#b7791f" }} />
      </AreaChart>
    </ResponsiveContainer>
  );
}

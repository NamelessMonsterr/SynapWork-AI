/**
 * components/evaluations/SHAPWaterfall.tsx — Phase 3: animated bars
 * Bars grow in from left on mount using framer-motion custom animation.
 */

import { motion } from "framer-motion";
import {
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
  ResponsiveContainer, Cell,
} from "recharts";

interface Score {
  criterion_name: string;
  score: number;
  contribution_pct: number;
  weight: number;
}

interface Props { scores: Score[]; overallScore: number; }

function barColor(score: number): string {
  if (score >= 0.75) return "#10b981";
  if (score >= 0.55) return "#f59e0b";
  return "#ef4444";
}

// Custom animated bar shape
function AnimatedBar(props: any) {
  const { x, y, width, height, fill } = props;
  return (
    <motion.rect
      x={x} y={y} height={height} fill={fill} rx={4}
      initial={{ width: 0 }}
      animate={{ width }}
      transition={{ duration: 0.6, ease: "easeOut", delay: (props.index ?? 0) * 0.08 }}
    />
  );
}

export function SHAPWaterfall({ scores, overallScore }: Props) {
  const data = [...scores]
    .sort((a, b) => b.contribution_pct - a.contribution_pct)
    .map(s => ({
      name: s.criterion_name.length > 20 ? s.criterion_name.slice(0, 18) + "…" : s.criterion_name,
      fullName: s.criterion_name,
      contribution: +(s.contribution_pct * 100).toFixed(1),
      score: +(s.score * 100).toFixed(1),
      color: barColor(s.score),
    }));

  const overallLabel = overallScore >= 0.75 ? "Strong" : overallScore >= 0.55 ? "Developing" : "Needs support";
  const overallColor = overallScore >= 0.75 ? "#10b981" : overallScore >= 0.55 ? "#f59e0b" : "#ef4444";

  return (
    <div className="space-y-3">
      {/* Overall score pill */}
      <motion.div
        className="flex items-center justify-between px-1"
        initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ duration: 0.3 }}
      >
        <span className="text-xs text-muted-foreground">Weighted overall</span>
        <span className="text-sm font-bold tabular-nums" style={{ color: overallColor }}>
          {(overallScore * 100).toFixed(0)}% — {overallLabel}
        </span>
      </motion.div>

      <ResponsiveContainer width="100%" height={220}>
        <BarChart data={data} layout="vertical" margin={{ left: 4, right: 40, top: 2, bottom: 2 }}>
          <CartesianGrid strokeDasharray="3 3" horizontal={false} />
          <XAxis
            type="number" domain={[0, 35]} tickFormatter={v => `${v}%`}
            tick={{ fontSize: 10, fill: "hsl(var(--muted-foreground))" }}
            axisLine={false} tickLine={false}
          />
          <YAxis
            type="category" dataKey="name" width={118}
            tick={{ fontSize: 11, fill: "hsl(var(--foreground))" }}
            axisLine={false} tickLine={false}
          />
          <Tooltip
            cursor={{ fill: "hsl(var(--accent))" }}
            content={({ active, payload }) => {
              if (!active || !payload?.length) return null;
              const d = payload[0].payload;
              return (
                <div className="glass-card p-3 text-xs space-y-1.5 shadow-lg border">
                  <p className="font-semibold text-foreground">{d.fullName}</p>
                  <div className="flex gap-4">
                    <div>
                      <p className="text-muted-foreground">Raw score</p>
                      <p className="font-bold text-foreground">{d.score}%</p>
                    </div>
                    <div>
                      <p className="text-muted-foreground">Contribution</p>
                      <p className="font-bold text-foreground">{d.contribution}%</p>
                    </div>
                  </div>
                </div>
              );
            }}
          />
          <Bar
            dataKey="contribution"
            radius={[0, 4, 4, 0]}
            shape={<AnimatedBar />}
            label={{
              position: "right",
              formatter: (v: number) => `${v}%`,
              fontSize: 10,
              fill: "hsl(var(--muted-foreground))",
            }}
          >
            {data.map((entry, i) => (
              <Cell key={i} fill={entry.color} />
            ))}
          </Bar>
        </BarChart>
      </ResponsiveContainer>

      {/* Legend */}
      <div className="flex items-center gap-4 px-1 pt-1 border-t">
        {[["#10b981", "Strong (≥75%)"], ["#f59e0b", "Developing (55–75%)"], ["#ef4444", "Needs support (<55%)"]].map(([color, label]) => (
          <div key={label} className="flex items-center gap-1.5">
            <span className="w-2.5 h-2.5 rounded-sm flex-shrink-0" style={{ background: color }} />
            <span className="text-[10px] text-muted-foreground">{label}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

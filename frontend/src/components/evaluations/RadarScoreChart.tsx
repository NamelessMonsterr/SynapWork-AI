import { RadarChart, PolarGrid, PolarAngleAxis, Radar, ResponsiveContainer, Tooltip } from "recharts";

interface Score { criterion_name: string; score: number; }

export function RadarScoreChart({ scores }: { scores: Score[] }) {
  const data = scores.map(s => ({
    subject: s.criterion_name.split(" ")[0],
    fullName: s.criterion_name,
    score: +(s.score * 100).toFixed(1),
  }));

  return (
    <ResponsiveContainer width="100%" height={220}>
      <RadarChart data={data} margin={{ top: 4, right: 16, bottom: 4, left: 16 }}>
        <PolarGrid stroke="hsl(var(--border))" />
        <PolarAngleAxis dataKey="subject" tick={{ fontSize: 11, fill: "hsl(var(--muted-foreground))" }} />
        <Radar name="Score" dataKey="score" stroke="#b7791f" fill="#f7c948" fillOpacity={0.25} strokeWidth={2} dot={{ r: 3, fill: "#b7791f" }} />
        <Tooltip
          content={({ active, payload }) => {
            if (!active || !payload?.length) return null;
            const d = payload[0].payload;
            return (
              <div className="glass-card p-2 text-xs shadow-lg">
                <p className="font-semibold">{d.fullName}</p>
                <p className="text-amber-700 font-bold">{d.score}%</p>
              </div>
            );
          }}
        />
      </RadarChart>
    </ResponsiveContainer>
  );
}

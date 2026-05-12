/**
 * components/analytics/PrivacyBadge.tsx — Phase 3 enhanced with PrivacyPanel
 */

import { motion } from "framer-motion";
import { ShieldCheck, ShieldOff } from "lucide-react";
import { cn } from "@/lib/utils";

interface Props { cohortSize: number; minCohort: number; suppressed: boolean; className?: string; }

export function PrivacyBadge({ cohortSize, minCohort, suppressed, className }: Props) {
  if (suppressed) {
    return (
      <motion.span initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }}
        className={cn("inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium border",
          "bg-amber-50 text-amber-700 border-amber-200",
          "dark:bg-amber-950 dark:text-amber-400 dark:border-amber-800", className)}
        title={`Suppressed — cohort (${cohortSize}) < minimum (${minCohort})`}
      >
        <ShieldOff className="w-3.5 h-3.5" />
        Suppressed · cohort &lt; {minCohort}
      </motion.span>
    );
  }
  return (
    <motion.span initial={{ opacity: 0, scale: 0.9 }} animate={{ opacity: 1, scale: 1 }}
      className={cn("privacy-badge", className)}
      title={`Aggregated · ${cohortSize} people in cohort`}
    >
      <ShieldCheck className="w-3.5 h-3.5" />
      Privacy-safe · {cohortSize} aggregated
    </motion.span>
  );
}

/** Expanded privacy principle explainer — used on analytics page */
export function PrivacyPanel() {
  const cols = [
    {
      emoji: "🚫", title: "Never collected",
      color: "border-l-destructive/60",
      items: ["Individual keystrokes / activity logs", "Message content or tone", "Personal location data", "Time-on-site or idle tracking"],
    },
    {
      emoji: "✅", title: "Collected & aggregated",
      color: "border-l-emerald-500",
      items: ["Task completion (team-level only)", "Workflow velocity (team-level only)", "Evaluation criterion scores", "Role / department (anonymised)"],
    },
  ];

  return (
    <div className="space-y-4">
      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        {cols.map((col, i) => (
          <motion.div key={col.title}
            initial={{ opacity: 0, y: 12 }} animate={{ opacity: 1, y: 0 }}
            transition={{ delay: i * 0.1 }}
            className={cn("glass-card p-4 border-l-4", col.color)}
          >
            <p className="text-sm font-semibold mb-2">{col.emoji} {col.title}</p>
            <ul className="space-y-1.5">
              {col.items.map(item => (
                <li key={item} className="text-xs text-muted-foreground flex items-start gap-1.5">
                  <span className="w-1 h-1 rounded-full bg-current opacity-50 flex-shrink-0 mt-1.5" />
                  {item}
                </li>
              ))}
            </ul>
          </motion.div>
        ))}
      </div>
      <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} transition={{ delay: 0.25 }}
        className="glass-card p-4 border-primary/20 bg-primary/5">
        <p className="text-xs text-muted-foreground leading-relaxed">
          <span className="font-semibold text-amber-700">Cohort enforcement:</span>{" "}
          Minimum cohort of <strong>5</strong> is enforced at the <em>database query level</em> — not just hidden in the UI.
          Even superusers cannot bypass this boundary. Below-threshold requests receive a{" "}
          <code className="font-mono text-[10px] bg-muted px-1 py-0.5 rounded">403 Suppressed</code> response.
        </p>
      </motion.div>
    </div>
  );
}

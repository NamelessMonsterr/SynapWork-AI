import { CheckCircle2, Info, ShieldAlert } from "lucide-react";
import { cn } from "@/lib/utils";

const CONFIGS = {
  low: {
    label: "Low Bias Risk",
    description: "Scores are consistent across criteria. No single dimension dominates the result.",
    icon: CheckCircle2,
    classes: "border-emerald-200 bg-emerald-50 text-emerald-800 dark:border-emerald-800 dark:bg-emerald-950 dark:text-emerald-300",
    iconClass: "text-emerald-500",
    barClass: "bg-emerald-500",
    barWidth: "w-1/4",
  },
  medium: {
    label: "Medium Bias Risk",
    description: "Moderate score variance detected. Review whether a single criterion is being over-weighted by the evaluator.",
    icon: Info,
    classes: "border-amber-200 bg-amber-50 text-amber-800 dark:border-amber-800 dark:bg-amber-950 dark:text-amber-300",
    iconClass: "text-amber-500",
    barClass: "bg-amber-500",
    barWidth: "w-2/4",
  },
  high: {
    label: "High Bias Risk",
    description: "High variance across criteria suggests potential evaluator bias. Consider a second review or calibration session.",
    icon: ShieldAlert,
    classes: "border-red-200 bg-red-50 text-red-800 dark:border-red-800 dark:bg-red-950 dark:text-red-300",
    iconClass: "text-red-500",
    barClass: "bg-red-500",
    barWidth: "w-3/4",
  },
};

export function BiasIndicator({ level }: { level: "low" | "medium" | "high" }) {
  const config = CONFIGS[level];
  const Icon = config.icon;

  return (
    <div className={cn("rounded-md border p-4 flex gap-4", config.classes)}>
      <Icon className={cn("w-5 h-5 flex-shrink-0 mt-0.5", config.iconClass)} />
      <div className="flex-1 space-y-2">
        <div className="flex items-center justify-between">
          <p className="text-sm font-semibold">{config.label}</p>
          <span className="text-xs uppercase tracking-widest font-bold opacity-60">{level}</span>
        </div>
        <div className="h-1.5 rounded-full bg-current/10 overflow-hidden">
          <div className={cn("h-full rounded-full transition-all", config.barClass, config.barWidth)} />
        </div>
        <p className="text-xs opacity-80 leading-relaxed">{config.description}</p>
      </div>
    </div>
  );
}

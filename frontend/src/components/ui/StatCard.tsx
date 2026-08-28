import { LucideIcon } from "lucide-react";
import { Card } from "./Card";
import { cn } from "@/lib/cn";

interface StatCardProps {
  label: string;
  value: string | number;
  icon: LucideIcon;
  trend?: { value: string; positive: boolean };
  tone?: "brand" | "qa" | "danger" | "warning";
}

const toneIconClasses = {
  brand: "text-brand-400 bg-brand-500/10",
  qa: "text-qa-500 bg-qa-500/10",
  danger: "text-danger bg-danger/10",
  warning: "text-warning bg-warning/10",
};

export function StatCard({
  label,
  value,
  icon: Icon,
  trend,
  tone = "brand",
}: StatCardProps) {
  return (
    <Card className="p-5">
      <div className="flex items-start justify-between">
        <div>
          <p className="text-sm text-text-secondary">{label}</p>
          <p className="mt-2 font-display text-2xl font-semibold text-text-primary">
            {value}
          </p>
        </div>
        <div className={cn("rounded-lg p-2", toneIconClasses[tone])}>
          <Icon size={18} strokeWidth={2} />
        </div>
      </div>
      {trend && (
        <p
          className={cn(
            "mt-3 text-xs font-medium",
            trend.positive ? "text-qa-500" : "text-danger"
          )}
        >
          {trend.value}
        </p>
      )}
    </Card>
  );
}

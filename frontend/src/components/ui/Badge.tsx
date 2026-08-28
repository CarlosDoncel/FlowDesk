import { HTMLAttributes } from "react";
import { cn } from "@/lib/cn";

type Tone = "neutral" | "brand" | "qa" | "danger" | "warning" | "info";

const toneClasses: Record<Tone, string> = {
  neutral: "bg-bg-elevated text-text-secondary border-border",
  brand: "bg-brand-500/10 text-brand-400 border-brand-500/30",
  qa: "bg-qa-500/10 text-qa-500 border-qa-500/30",
  danger: "bg-danger/10 text-danger border-danger/30",
  warning: "bg-warning/10 text-warning border-warning/30",
  info: "bg-info/10 text-info border-info/30",
};

interface BadgeProps extends HTMLAttributes<HTMLSpanElement> {
  tone?: Tone;
}

export function Badge({ className, tone = "neutral", ...props }: BadgeProps) {
  return (
    <span
      className={cn(
        "inline-flex items-center gap-1 rounded-md border px-2 py-0.5 text-xs font-medium",
        toneClasses[tone],
        className
      )}
      {...props}
    />
  );
}

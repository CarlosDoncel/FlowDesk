import { NavLink } from "react-router-dom";
import {
  LayoutDashboard,
  FolderKanban,
  SquareCheckBig,
  Bug,
  FlaskConical,
} from "lucide-react";
import { cn } from "@/lib/cn";

const ITEMS = [
  { to: "/", label: "Home", icon: LayoutDashboard, end: true },
  { to: "/projects", label: "Projects", icon: FolderKanban },
  { to: "/tasks", label: "Tasks", icon: SquareCheckBig },
  { to: "/bugs", label: "Bugs", icon: Bug },
  { to: "/testing", label: "Testing", icon: FlaskConical },
];

export function MobileNav() {
  return (
    <nav className="fixed inset-x-0 bottom-0 z-40 flex h-14 items-stretch border-t border-border bg-bg-surface/95 backdrop-blur lg:hidden">
      {ITEMS.map(({ to, label, icon: Icon, end }) => (
        <NavLink
          key={to}
          to={to}
          end={end}
          className={({ isActive }) =>
            cn(
              "flex flex-1 flex-col items-center justify-center gap-0.5 text-[10px] font-medium",
              isActive ? "text-brand-400" : "text-text-muted"
            )
          }
        >
          <Icon size={19} strokeWidth={2} />
          {label}
        </NavLink>
      ))}
    </nav>
  );
}

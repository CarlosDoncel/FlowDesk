import { useEffect, useState } from "react";
import { Search } from "lucide-react";
import { CommandPalette } from "@/components/ui/CommandPalette";
import { NotificationsBell } from "@/components/layout/NotificationsBell";

export function Topbar({ title }: { title: string }) {
  const [paletteOpen, setPaletteOpen] = useState(false);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        setPaletteOpen(true);
      }
    }
    document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, []);

  return (
    <>
      <header className="flex h-14 shrink-0 items-center justify-between border-b border-border px-4 lg:px-6">
        <h1 className="font-display text-[15px] font-semibold text-text-primary">
          {title}
        </h1>

        <div className="flex items-center gap-2">
          <button
            onClick={() => setPaletteOpen(true)}
            className="flex items-center gap-2 rounded-lg border border-border bg-bg-surface px-3 py-1.5 text-sm text-text-muted hover:text-text-secondary"
          >
            <Search size={14} />
            <span className="hidden sm:inline">Search…</span>
            <kbd className="hidden rounded border border-border px-1 text-[10px] sm:inline">
              ⌘K
            </kbd>
          </button>
          <NotificationsBell />
        </div>
      </header>

      <CommandPalette open={paletteOpen} onClose={() => setPaletteOpen(false)} />
    </>
  );
}

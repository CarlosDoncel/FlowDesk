import { useEffect, useState } from "react";
import { useNavigate } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import { Search, FolderKanban, SquareCheckBig, Bug, FlaskConical } from "lucide-react";
import * as searchApi from "@/features/search/api";
import { SearchResult } from "@/features/search/api";

interface CommandPaletteProps {
  open: boolean;
  onClose: () => void;
}

const ICONS: Record<SearchResult["type"], typeof FolderKanban> = {
  project: FolderKanban,
  task: SquareCheckBig,
  bug: Bug,
  test_case: FlaskConical,
};

const ROUTE_BY_TYPE: Record<SearchResult["type"], string> = {
  project: "/projects",
  task: "/tasks",
  bug: "/bugs",
  test_case: "/testing",
};

function useDebouncedValue<T>(value: T, delayMs: number): T {
  const [debounced, setDebounced] = useState(value);
  useEffect(() => {
    const timer = setTimeout(() => setDebounced(value), delayMs);
    return () => clearTimeout(timer);
  }, [value, delayMs]);
  return debounced;
}

export function CommandPalette({ open, onClose }: CommandPaletteProps) {
  const navigate = useNavigate();
  const [query, setQuery] = useState("");
  const debouncedQuery = useDebouncedValue(query, 250);

  const { data: results, isFetching } = useQuery({
    queryKey: ["global-search", debouncedQuery],
    queryFn: () => searchApi.search(debouncedQuery),
    enabled: open && debouncedQuery.trim().length >= 2,
  });

  useEffect(() => {
    if (!open) setQuery("");
  }, [open]);

  useEffect(() => {
    function onKeyDown(e: KeyboardEvent) {
      if (e.key === "Escape") onClose();
    }
    if (open) document.addEventListener("keydown", onKeyDown);
    return () => document.removeEventListener("keydown", onKeyDown);
  }, [open, onClose]);

  if (!open) return null;

  function handleSelect(result: SearchResult) {
    navigate(ROUTE_BY_TYPE[result.type]);
    onClose();
  }

  const showEmpty =
    debouncedQuery.trim().length >= 2 && !isFetching && results && results.length === 0;
  const showHint = debouncedQuery.trim().length < 2;

  return (
    <div
      className="fixed inset-0 z-50 flex items-start justify-center bg-black/60 pt-[12vh]"
      onClick={onClose}
    >
      <div
        className="w-full max-w-lg overflow-hidden rounded-xl border border-border bg-bg-surface shadow-2xl"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-2.5 border-b border-border px-4 py-3">
          <Search size={16} className="text-text-muted" />
          <input
            autoFocus
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search projects, tasks, bugs, test cases…"
            className="flex-1 bg-transparent text-sm text-text-primary placeholder:text-text-muted focus:outline-none"
          />
          <kbd className="rounded border border-border px-1.5 py-0.5 text-[10px] text-text-muted">
            Esc
          </kbd>
        </div>
        <div className="max-h-80 overflow-y-auto p-2">
          {showHint && (
            <p className="px-2 py-3 text-center text-xs text-text-muted">
              Keep typing to search…
            </p>
          )}
          {!showHint && isFetching && (
            <p className="px-2 py-3 text-center text-xs text-text-muted">Searching…</p>
          )}
          {showEmpty && (
            <p className="px-2 py-3 text-center text-xs text-text-muted">
              No results for "{debouncedQuery}"
            </p>
          )}
          {results && results.length > 0 && (
            <>
              <p className="px-2 py-1.5 text-xs font-medium text-text-muted">Results</p>
              {results.map((r) => {
                const Icon = ICONS[r.type];
                return (
                  <button
                    key={`${r.type}-${r.id}`}
                    onClick={() => handleSelect(r)}
                    className="flex w-full items-center gap-3 rounded-lg px-2.5 py-2 text-left hover:bg-bg-elevated"
                  >
                    <Icon size={16} className="text-text-secondary" />
                    <span className="flex-1 truncate text-sm text-text-primary">{r.title}</span>
                    <span className="font-mono text-xs text-text-muted">{r.subtitle}</span>
                  </button>
                );
              })}
            </>
          )}
        </div>
      </div>
    </div>
  );
}

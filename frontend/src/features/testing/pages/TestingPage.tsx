import { useState, FormEvent } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { Plus, CheckCircle2, XCircle, GitBranch, FlaskConical } from "lucide-react";
import { Card, CardHeader, CardContent } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { Button } from "@/components/ui/Button";
import { EmptyState } from "@/components/ui/EmptyState";
import * as testingApi from "@/features/testing/api";
import * as projectsApi from "@/features/projects/api";
import { TestCaseStatus } from "@/features/testing/api";

const statusTone = {
  not_run: "neutral",
  passed: "qa",
  failed: "danger",
  blocked: "warning",
} as const;

const STATUS_OPTIONS: TestCaseStatus[] = ["not_run", "passed", "failed", "blocked"];

export function TestingPage() {
  const queryClient = useQueryClient();
  const [selectedProjectId, setSelectedProjectId] = useState<string>("");
  const [isCreatingCase, setIsCreatingCase] = useState(false);
  const [isLoggingRun, setIsLoggingRun] = useState(false);
  const [caseTitle, setCaseTitle] = useState("");
  const [suiteName, setSuiteName] = useState("Unit Tests");
  const [totalTests, setTotalTests] = useState(10);
  const [passedCount, setPassedCount] = useState(10);

  const { data: projects } = useQuery({
    queryKey: ["projects"],
    queryFn: projectsApi.listProjects,
  });
  const activeProjectId = selectedProjectId || projects?.[0]?.id || "";

  const { data: testCases, isLoading: casesLoading } = useQuery({
    queryKey: ["test-cases", activeProjectId],
    queryFn: () => testingApi.listTestCases(activeProjectId),
    enabled: !!activeProjectId,
  });

  const { data: suiteRuns } = useQuery({
    queryKey: ["test-runs-latest", activeProjectId],
    queryFn: () => testingApi.latestRunPerSuite(activeProjectId),
    enabled: !!activeProjectId,
  });

  const createCaseMutation = useMutation({
    mutationFn: testingApi.createTestCase,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["test-cases", activeProjectId] });
      setIsCreatingCase(false);
      setCaseTitle("");
    },
  });

  const statusMutation = useMutation({
    mutationFn: ({ id, status }: { id: string; status: TestCaseStatus }) =>
      testingApi.updateTestCaseStatus(id, status),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["test-cases", activeProjectId] });
      queryClient.invalidateQueries({ queryKey: ["activity"] });
    },
  });

  const runMutation = useMutation({
    mutationFn: testingApi.createTestRun,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["test-runs-latest", activeProjectId] });
      queryClient.invalidateQueries({ queryKey: ["activity"] });
      setIsLoggingRun(false);
    },
  });

  function handleCreateCase(e: FormEvent) {
    e.preventDefault();
    if (!caseTitle.trim() || !activeProjectId) return;
    createCaseMutation.mutate({ title: caseTitle, project_id: activeProjectId });
  }

  function handleLogRun(e: FormEvent) {
    e.preventDefault();
    if (!activeProjectId) return;
    runMutation.mutate({
      project_id: activeProjectId,
      suite_name: suiteName,
      total_tests: totalTests,
      passed: passedCount,
      failed: totalTests - passedCount,
    });
  }

  if (projects && projects.length === 0) {
    return (
      <EmptyState
        icon={FlaskConical}
        title="No projects yet"
        description="Create a project first — the Testing Center lives inside a project."
      />
    );
  }

  const totalCases = testCases?.length ?? 0;
  const passedCases = testCases?.filter((t) => t.status === "passed").length ?? 0;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h2 className="font-display text-xl font-semibold text-text-primary">Testing Center</h2>
          <select
            value={activeProjectId}
            onChange={(e) => setSelectedProjectId(e.target.value)}
            className="mt-1 rounded-md border border-border bg-bg-elevated px-2 py-1 text-sm text-text-secondary focus:outline-none"
          >
            {projects?.map((p) => (
              <option key={p.id} value={p.id}>
                {p.name}
              </option>
            ))}
          </select>
        </div>
        <div className="flex gap-2">
          <Button size="sm" variant="secondary" onClick={() => setIsLoggingRun((v) => !v)} disabled={!activeProjectId}>
            <GitBranch size={15} /> Log test run
          </Button>
          <Button size="sm" onClick={() => setIsCreatingCase((v) => !v)} disabled={!activeProjectId}>
            <Plus size={15} /> New test case
          </Button>
        </div>
      </div>

      {isLoggingRun && (
        <Card className="p-4">
          <form onSubmit={handleLogRun} className="flex flex-wrap items-end gap-3">
            <div>
              <label className="mb-1.5 block text-xs font-medium text-text-secondary">Suite</label>
              <select
                value={suiteName}
                onChange={(e) => setSuiteName(e.target.value)}
                className="rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-primary focus:outline-none"
              >
                <option>Unit Tests</option>
                <option>Integration Tests</option>
                <option>API Tests</option>
                <option>E2E Tests</option>
              </select>
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-text-secondary">Total tests</label>
              <input
                type="number"
                min={0}
                value={totalTests}
                onChange={(e) => setTotalTests(Number(e.target.value))}
                className="w-24 rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-primary focus:outline-none"
              />
            </div>
            <div>
              <label className="mb-1.5 block text-xs font-medium text-text-secondary">Passed</label>
              <input
                type="number"
                min={0}
                max={totalTests}
                value={passedCount}
                onChange={(e) => setPassedCount(Number(e.target.value))}
                className="w-24 rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-primary focus:outline-none"
              />
            </div>
            <Button type="submit" size="sm" disabled={runMutation.isPending}>
              Log run
            </Button>
            <Button type="button" variant="secondary" size="sm" onClick={() => setIsLoggingRun(false)}>
              Cancel
            </Button>
          </form>
          <p className="mt-2 text-xs text-text-muted">
            In a real deployment this gets posted automatically by the CI/CD pipeline. For now, log it manually to simulate a run.
          </p>
        </Card>
      )}

      {isCreatingCase && (
        <Card className="p-4">
          <form onSubmit={handleCreateCase} className="flex gap-2">
            <input
              autoFocus
              value={caseTitle}
              onChange={(e) => setCaseTitle(e.target.value)}
              placeholder='e.g. "User can login with valid credentials"'
              className="flex-1 rounded-lg border border-border bg-bg-elevated px-3 py-2 text-sm text-text-primary placeholder:text-text-muted focus:outline-none"
            />
            <Button type="submit" size="sm" disabled={createCaseMutation.isPending}>
              Add
            </Button>
            <Button type="button" variant="secondary" size="sm" onClick={() => setIsCreatingCase(false)}>
              Cancel
            </Button>
          </form>
        </Card>
      )}

      <div className="grid grid-cols-2 gap-4 lg:grid-cols-4">
        {["Unit Tests", "Integration Tests", "API Tests", "E2E Tests"].map((suite) => {
          const run = suiteRuns?.find((r) => r.suite_name === suite);
          return (
            <Card key={suite} className="p-5">
              <p className="text-sm text-text-secondary">{suite}</p>
              {run ? (
                <>
                  <p className="mt-2 font-display text-2xl font-semibold text-text-primary">
                    {run.passed}/{run.total_tests}
                  </p>
                  <div className="mt-3 h-1.5 w-full overflow-hidden rounded-full bg-bg-elevated">
                    <div
                      className="h-full rounded-full bg-qa-500"
                      style={{ width: `${(run.passed / run.total_tests) * 100}%` }}
                    />
                  </div>
                  {run.failed > 0 && <p className="mt-2 text-xs text-danger">{run.failed} failing</p>}
                </>
              ) : (
                <p className="mt-2 text-sm text-text-muted">No runs logged yet</p>
              )}
            </Card>
          );
        })}
      </div>

      <Card>
        <CardHeader>
          <h3 className="font-display text-sm font-semibold text-text-primary">Test cases</h3>
          <span className="text-xs text-text-muted">
            {passedCases}/{totalCases} passed
          </span>
        </CardHeader>
        <CardContent>
          {casesLoading && <p className="text-sm text-text-muted">Loading test cases…</p>}
          {testCases && testCases.length === 0 && (
            <EmptyState
              icon={FlaskConical}
              title="No test cases yet"
              description="Document what should be tested — you can mark results as you run them."
              actionLabel="New test case"
              onAction={() => setIsCreatingCase(true)}
            />
          )}
          {testCases && testCases.length > 0 && (
            <div className="space-y-2">
              {testCases.map((tc) => (
                <div
                  key={tc.id}
                  className="flex flex-wrap items-center justify-between gap-2 rounded-lg border border-border px-3 py-2.5"
                >
                  <div>
                    <p className="text-sm font-medium text-text-primary">{tc.title}</p>
                    {tc.expected_result && (
                      <p className="text-xs text-text-muted">Expected: {tc.expected_result}</p>
                    )}
                  </div>
                  <div className="flex items-center gap-2">
                    <Badge tone={statusTone[tc.status]}>{tc.status.replace("_", " ")}</Badge>
                    <select
                      value={tc.status}
                      onChange={(e) =>
                        statusMutation.mutate({ id: tc.id, status: e.target.value as TestCaseStatus })
                      }
                      className="rounded-md border border-border bg-bg-elevated px-2 py-1 text-xs text-text-secondary focus:outline-none"
                    >
                      {STATUS_OPTIONS.map((s) => (
                        <option key={s} value={s}>
                          Mark as {s.replace("_", " ")}
                        </option>
                      ))}
                    </select>
                  </div>
                </div>
              ))}
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}

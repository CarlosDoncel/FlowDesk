import { createBrowserRouter } from "react-router-dom";
import { AppShell } from "@/components/layout/AppShell";
import { RequireAuth } from "@/components/layout/RequireAuth";
import { DashboardPage } from "@/features/dashboard/pages/DashboardPage";
import { ProjectsPage } from "@/features/projects/pages/ProjectsPage";
import { TasksPage } from "@/features/tasks/pages/TasksPage";
import { BugsPage } from "@/features/bugs/pages/BugsPage";
import { TestingPage } from "@/features/testing/pages/TestingPage";
import { AnalyticsPage } from "@/features/analytics/pages/AnalyticsPage";
import { SettingsPage } from "@/features/settings/pages/SettingsPage";
import { LoginPage } from "@/features/auth/pages/LoginPage";

export const router = createBrowserRouter([
  {
    path: "/login",
    element: <LoginPage />,
  },
  {
    element: <RequireAuth />,
    children: [
      {
        path: "/",
        element: <AppShell />,
        children: [
          { index: true, element: <DashboardPage />, handle: { title: "Dashboard" } },
          { path: "projects", element: <ProjectsPage />, handle: { title: "Projects" } },
          { path: "tasks", element: <TasksPage />, handle: { title: "Tasks" } },
          { path: "bugs", element: <BugsPage />, handle: { title: "Bugs" } },
          { path: "testing", element: <TestingPage />, handle: { title: "Testing" } },
          { path: "analytics", element: <AnalyticsPage />, handle: { title: "Analytics" } },
          { path: "settings", element: <SettingsPage />, handle: { title: "Settings" } },
        ],
      },
    ],
  },
]);

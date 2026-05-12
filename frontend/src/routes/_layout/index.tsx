import { createFileRoute, redirect } from "@tanstack/react-router";

// /  →  redirect to /dashboard
export const Route = createFileRoute("/_layout/")({
  beforeLoad: () => {
    throw redirect({ to: "/dashboard" });
  },
  component: () => null,
});

import { createFileRoute, Link } from "@tanstack/react-router";
import { Brain, Home } from "lucide-react";

export const Route = createFileRoute("/404")({ component: NotFoundPage });

export function NotFoundPage() {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center gap-6 bg-background">
      <div className="w-16 h-16 rounded-md border border-primary/25 bg-secondary flex items-center justify-center">
        <Brain className="w-8 h-8 text-white" />
      </div>
      <div className="text-center">
        <h1 className="text-6xl font-black text-foreground mb-2">404</h1>
        <p className="text-muted-foreground">This page doesn't exist in the platform.</p>
      </div>
      <Link to="/dashboard" className="flex items-center gap-2 px-5 py-2.5 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition-opacity">
        <Home className="w-4 h-4" /> Back to Dashboard
      </Link>
    </div>
  );
}

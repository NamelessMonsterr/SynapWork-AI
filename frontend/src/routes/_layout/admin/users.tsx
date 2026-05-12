import { createFileRoute } from "@tanstack/react-router";
import { Users } from "lucide-react";
import { RoleGate } from "@/components/common/RoleGate";

export const Route = createFileRoute("/_layout/admin/users")({
  component: () => (
    <RoleGate allowed={["admin"]}>
      <AdminUsersPage />
    </RoleGate>
  ),
});

function AdminUsersPage() {
  return (
    <div className="space-y-6">
      <div className="section-header">
        <div>
          <h1 className="section-title">User Management</h1>
          <p className="section-subtitle">Manage users, roles, and departments</p>
        </div>
        <button className="flex items-center gap-2 px-4 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium hover:opacity-90 transition-opacity">
          <Users className="w-4 h-4" />
          Invite User
        </button>
      </div>
      <div className="glass-card divide-y divide-border">
        {[1, 2, 3, 4, 5].map((i) => (
          <div key={i} className="p-4 flex items-center gap-4">
            <div className="h-9 w-9 skeleton rounded-full" />
            <div className="flex-1 space-y-1.5">
              <div className="h-4 w-40 skeleton rounded" />
              <div className="h-3 w-56 skeleton rounded" />
            </div>
            <div className="h-6 w-20 skeleton rounded-full" />
          </div>
        ))}
      </div>
    </div>
  );
}

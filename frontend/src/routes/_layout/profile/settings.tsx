import { createFileRoute } from "@tanstack/react-router";

export const Route = createFileRoute("/_layout/profile/settings")({
  component: ProfileSettingsPage,
});

function ProfileSettingsPage() {
  return (
    <div className="max-w-2xl space-y-6">
      <div>
        <h1 className="section-title">Profile Settings</h1>
        <p className="section-subtitle">Update your personal information and preferences</p>
      </div>
      <div className="glass-card p-6 space-y-4">
        {["Full Name", "Email", "Job Title", "Department"].map((label) => (
          <div key={label} className="space-y-1.5">
            <label className="text-sm font-medium text-foreground">{label}</label>
            <div className="h-10 skeleton rounded-lg" />
          </div>
        ))}
        <div className="pt-2">
          <button disabled className="px-6 py-2 rounded-lg bg-primary text-primary-foreground text-sm font-medium opacity-60 cursor-not-allowed">
            Save Changes
          </button>
        </div>
      </div>
    </div>
  );
}

import { useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { motion } from "framer-motion";
import { CheckCircle2, AlertTriangle, Clock, FileText, Shield } from "lucide-react";
import { PageWrapper } from "@/components/common/PageWrapper";
import { RoleGate } from "@/components/common/RoleGate";
import { apiClient } from "@/lib/api";

export const Route = createFileRoute("/_layout/admin/verification")({
  component: () => (
    <RoleGate allowed={["admin", "manager"]}>
      <VerificationPage />
    </RoleGate>
  ),
});

const STATUS_META: Record<string, { label: string; color: string; bg: string }> = {
  pending:   { label: "Pending",   color: "text-amber-400",  bg: "bg-amber-400/10" },
  extracted: { label: "Extracted", color: "text-blue-400",   bg: "bg-blue-400/10" },
  verified:  { label: "Verified",  color: "text-emerald-400",bg: "bg-emerald-400/10" },
  flagged:   { label: "Flagged",   color: "text-red-400",    bg: "bg-red-400/10" },
  rejected:  { label: "Rejected",  color: "text-red-500",    bg: "bg-red-500/10" },
};

function DocRow({ doc, onAction }: { doc: any; onAction: (id: string, action: string, note?: string) => void }) {
  const m = STATUS_META[doc.status] ?? STATUS_META["pending"];
  let extracted: Record<string, any> = {};
  try { extracted = JSON.parse(doc.extracted_data_json || "{}"); } catch {}
  let flags: string[] = [];
  try { flags = JSON.parse(doc.fraud_flags_json || "[]"); } catch {}

  const name = extracted.full_name || extracted.employee_name || extracted.candidate_name || "—";

  return (
    <motion.tr layout initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="border-b border-border/40 hover:bg-accent/30 transition-colors">
      <td className="py-3 px-4">
        <p className="text-sm font-medium">{name}</p>
        <p className="text-xs text-muted-foreground truncate max-w-[140px]">{doc.filename}</p>
      </td>
      <td className="py-3 px-4 text-sm capitalize">{doc.document_type.replace(/_/g, " ")}</td>
      <td className="py-3 px-4">
        <span className={`text-xs font-medium px-2 py-1 rounded-full ${m.color} ${m.bg}`}>{m.label}</span>
      </td>
      <td className="py-3 px-4">
        {doc.ai_summary && <p className="text-xs text-muted-foreground max-w-xs truncate">{doc.ai_summary}</p>}
        {flags.map((f, i) => <p key={i} className="text-xs text-red-400">⚠ {f}</p>)}
      </td>
      <td className="py-3 px-4">
        {doc.status !== "verified" && doc.status !== "rejected" && (
          <div className="flex items-center gap-2">
            <button onClick={() => onAction(doc.id, "verify")}
              className="text-xs px-2.5 py-1 rounded-lg bg-emerald-500/15 text-emerald-400 hover:bg-emerald-500/25 transition">
              ✓ Verify
            </button>
            <button onClick={() => onAction(doc.id, "flag", "Manual flag")}
              className="text-xs px-2.5 py-1 rounded-lg bg-amber-500/15 text-amber-400 hover:bg-amber-500/25 transition">
              ⚠ Flag
            </button>
            <button onClick={() => onAction(doc.id, "reject")}
              className="text-xs px-2.5 py-1 rounded-lg bg-red-500/15 text-red-400 hover:bg-red-500/25 transition">
              ✕ Reject
            </button>
          </div>
        )}
        {(doc.status === "verified" || doc.status === "rejected") && (
          <span className="text-xs text-muted-foreground italic">Reviewed</span>
        )}
      </td>
    </motion.tr>
  );
}

function VerificationPage() {
  const [filter, setFilter] = useState<string>("all");
  const qc = useQueryClient();

  const { data, isLoading } = useQuery({
    queryKey: ["all-docs", filter],
    queryFn: () => apiClient<{ data: any[]; count: number }>(`/documents/all${filter !== "all" ? `?status_filter=${filter}` : ""}`),
  });

  const action = useMutation({
    mutationFn: ({ id, act, note }: { id: string; act: string; note?: string }) =>
      apiClient(`/documents/${id}/verify`, { method: "PATCH", body: JSON.stringify({ action: act, review_note: note ?? null }) }),
    onSuccess: () => qc.invalidateQueries({ queryKey: ["all-docs"] }),
  });

  const docs = data?.data ?? [];
  const counts = {
    all: data?.count ?? 0,
    extracted: docs.filter((d: any) => d.status === "extracted").length,
    flagged: docs.filter((d: any) => d.status === "flagged").length,
    verified: docs.filter((d: any) => d.status === "verified").length,
  };

  const FILTERS = [
    { key: "all",      label: "All",      count: counts.all,      Icon: FileText,      color: "text-foreground" },
    { key: "extracted",label: "Pending",  count: counts.extracted,Icon: Clock,         color: "text-blue-400" },
    { key: "flagged",  label: "Flagged",  count: counts.flagged,  Icon: AlertTriangle, color: "text-red-400" },
    { key: "verified", label: "Verified", count: counts.verified, Icon: CheckCircle2,  color: "text-emerald-400" },
  ];

  return (
    <PageWrapper title="HR Verification Queue">
      <div className="max-w-6xl mx-auto space-y-6">
        <div>
          <h1 className="text-2xl font-bold flex items-center gap-2"><Shield size={22} className="text-primary" />HR Verification Queue</h1>
          <p className="text-sm text-muted-foreground mt-1">AI-extracted document data ready for HR review. Approve, flag, or reject each document.</p>
        </div>

        {/* Stats */}
        <div className="grid grid-cols-4 gap-3">
          {FILTERS.map(f => (
            <button key={f.key} onClick={() => setFilter(f.key)}
              className={`glass-card p-4 rounded-md text-left transition hover:scale-[1.02] ${filter === f.key ? "ring-1 ring-primary" : ""}`}>
              <f.Icon size={16} className={`${f.color} mb-1`} />
              <p className="text-xl font-bold">{f.count}</p>
              <p className="text-xs text-muted-foreground">{f.label}</p>
            </button>
          ))}
        </div>

        {/* Table */}
        <div className="glass-card rounded-md overflow-hidden">
          <table className="w-full">
            <thead>
              <tr className="border-b border-border/60 text-xs text-muted-foreground">
                <th className="text-left py-3 px-4 font-medium">Employee / File</th>
                <th className="text-left py-3 px-4 font-medium">Type</th>
                <th className="text-left py-3 px-4 font-medium">Status</th>
                <th className="text-left py-3 px-4 font-medium">AI Summary</th>
                <th className="text-left py-3 px-4 font-medium">Actions</th>
              </tr>
            </thead>
            <tbody>
              {isLoading && (
                <tr><td colSpan={5} className="text-center py-10 text-sm text-muted-foreground">Loading documents…</td></tr>
              )}
              {!isLoading && docs.length === 0 && (
                <tr><td colSpan={5} className="text-center py-10 text-sm text-muted-foreground">No documents found</td></tr>
              )}
              {docs.map((doc: any) => (
                <DocRow key={doc.id} doc={doc} onAction={(id, act, note) => action.mutate({ id, act, note })} />
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </PageWrapper>
  );
}

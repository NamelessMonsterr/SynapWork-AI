import { useRef, useState } from "react";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import { AnimatePresence, motion } from "framer-motion";
import {
  AlertTriangle,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Clock,
  FileCheck,
  FileText,
  RefreshCw,
  Shield,
  Sparkles,
  Upload,
} from "lucide-react";
import { PageWrapper } from "@/components/common/PageWrapper";
import { apiClient } from "@/lib/api";
import { cn } from "@/lib/utils";
import { useCurrentUser } from "@/hooks/useAuth";

export const Route = createFileRoute("/_layout/documents")({ component: DocumentsPage });

const DOC_TYPES = [
  { value: "aadhaar", label: "Aadhaar Card", required: true },
  { value: "pan", label: "PAN Card", required: true },
  { value: "degree", label: "Degree Certificate", required: true },
  { value: "resume", label: "Resume / CV", required: false },
  { value: "experience_letter", label: "Experience Letter", required: false },
  { value: "offer_letter", label: "Offer Letter", required: false },
  { value: "certification", label: "Certification", required: false },
];

const STATUS_META: Record<string, { label: string; color: string; card: string; Icon: typeof Clock }> = {
  pending: { label: "Pending", color: "text-amber-300", card: "border-amber-500/20 bg-amber-500/6", Icon: Clock },
  extracted: { label: "Extracted", color: "text-sky-300", card: "border-sky-500/20 bg-sky-500/6", Icon: FileText },
  verified: { label: "Verified", color: "text-emerald-300", card: "border-emerald-500/20 bg-emerald-500/6", Icon: CheckCircle2 },
  flagged: { label: "Needs action", color: "text-red-300", card: "border-red-500/20 bg-red-500/6", Icon: AlertTriangle },
  rejected: { label: "Resubmit", color: "text-red-300", card: "border-red-500/20 bg-red-500/6", Icon: AlertTriangle },
};

type DocumentRecord = {
  id: string;
  document_type: string;
  filename: string;
  status: string;
  extracted_data_json?: string | null;
  fraud_flags_json?: string | null;
  ai_summary?: string | null;
};

type EmployeeRecipient = {
  id: string;
  email: string;
  full_name: string | null;
  job_title: string | null;
};

function DocumentsPage() {
  const { data: currentUser } = useCurrentUser();
  const isHrView = currentUser?.role === "admin" || currentUser?.role === "manager";
  const { data, isLoading } = useQuery({
    queryKey: ["my-docs", currentUser?.role],
    queryFn: () => apiClient<{ data: DocumentRecord[] }>("/documents/all"),
    enabled: !!currentUser && isHrView,
  });
  const docs = data?.data ?? [];
  const requiredDone = DOC_TYPES.filter((t) => t.required && docs.some((d) => d.document_type === t.value)).length;
  const pct = Math.round((requiredDone / DOC_TYPES.filter((t) => t.required).length) * 100);
  const verifiedCount = docs.filter((doc) => doc.status === "verified").length;
  const actionCount = docs.filter((doc) => doc.status === "flagged" || doc.status === "rejected").length;

  if (currentUser && !isHrView) {
    return <EmployeeProjectDocuments />;
  }

  return (
    <PageWrapper title="My Documents">
      <div className="space-y-6">
        <section className="glass-card overflow-hidden border border-border">
          <div className="border-b border-border bg-secondary/50 p-6">
            <div className="flex flex-col gap-5 xl:flex-row xl:items-end xl:justify-between">
              <div className="max-w-2xl space-y-2">
                <span className="inline-flex items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] text-emerald-300">
                  <Shield className="h-3.5 w-3.5" />
                  {isHrView ? "HR document intake" : "Project document hub"}
                </span>
                <h1 className="text-3xl font-semibold tracking-tight text-foreground">
                  {isHrView ? "Upload and review employee onboarding documents" : "Your project and onboarding documents in one place"}
                </h1>
                <p className="text-sm leading-relaxed text-muted-foreground">
                  {isHrView
                    ? "HR can upload documents for employees, inspect intake history, and move unclear cases into the verification queue."
                    : "Employees see the files they need for onboarding and project ramp-up. Internal HR review stays in the HR queue, not on this employee page."}
                </p>
              </div>
              <div className="grid grid-cols-3 gap-3">
                <DocStat label="Required" value={`${pct}%`} />
                <DocStat label="Approved" value={String(verifiedCount)} />
                <DocStat label="Action" value={String(actionCount)} />
              </div>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 border-t border-border p-6 lg:grid-cols-3">
            {isHrView ? (
              <>
                <TrustSignal title="Upload on behalf" detail="HR can attach required documents to the correct employee record." />
                <TrustSignal title="Intake history" detail="Uploaded files stay visible with status, extraction results, and action state." />
                <TrustSignal title="Escalate only exceptions" detail="Clear files move forward; unclear files can be handled in the HR queue." />
              </>
            ) : (
              <>
                <TrustSignal title="Project references" detail="Role-specific guides, API docs, and handoff notes remain visible for ramp-up." />
            <TrustSignal title="Required files" detail="Employees can see the onboarding and project files currently attached to their profile." />
                <TrustSignal title="HR requests only" detail="If HR needs a resubmission, the employee sees the action, not internal review logic." />
              </>
            )}
          </div>
        </section>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-[minmax(320px,0.9fr)_minmax(0,1.35fr)]">
          <div className="space-y-4">
            {isHrView ? <HrUploadZone /> : <ProjectDocumentPack />}
            <div className="glass-card rounded-md p-4">
              <div className="flex items-center justify-between text-sm">
                <span className="font-medium">{isHrView ? "Onboarding checklist" : "Required files"}</span>
                <span className={cn("font-bold", pct === 100 ? "text-emerald-300" : "text-amber-300")}>{pct}% complete</span>
              </div>
              <div className="mt-3 h-2 overflow-hidden rounded-full bg-secondary">
                <motion.div className={cn("h-full rounded-full", pct === 100 ? "bg-emerald-500" : "bg-primary")} initial={{ width: 0 }} animate={{ width: `${pct}%` }} transition={{ duration: 0.8, ease: "easeOut" }} />
              </div>
              <p className="mt-3 text-xs text-muted-foreground">
                {isHrView
                  ? (pct === 100 ? "All required documents are present for HR review." : "Required identity and qualification documents are still being collected.")
                  : (pct === 100 ? "All required files are present." : "Required onboarding files are still being collected.")}
              </p>
            </div>
          </div>

          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="text-lg font-semibold text-foreground">{isHrView ? "Upload history" : "Available files"}</h2>
                <p className="text-xs text-muted-foreground">
                  {isHrView ? "All employee document intake appears here for HR follow-up." : "Files attached to your current onboarding and project assignment appear here."}
                </p>
              </div>
              <span className="rounded-full border border-border bg-secondary/50 px-3 py-1 text-xs text-muted-foreground">
                {docs.length} documents
              </span>
            </div>

            {isLoading && <p className="py-12 text-center text-sm text-muted-foreground">Loading...</p>}
            {!isLoading && docs.length === 0 && (
              <div className="glass-card rounded-md p-10 text-center space-y-2">
                <FileText size={30} className="mx-auto text-muted-foreground/40" />
                <p className="text-sm font-medium">No documents available yet</p>
                <p className="text-xs text-muted-foreground">Project and onboarding files will appear here when assigned.</p>
              </div>
            )}

            <AnimatePresence>{docs.map((doc) => <DocCard key={doc.id} doc={doc} />)}</AnimatePresence>
          </div>
        </div>
      </div>
    </PageWrapper>
  );
}

function EmployeeProjectDocuments() {
  return (
    <PageWrapper title="Project Documents">
      <div className="space-y-6">
        <section className="glass-card overflow-hidden border border-border">
          <div className="border-b border-border bg-secondary/50 p-6">
            <div className="max-w-3xl space-y-2">
              <span className="inline-flex items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/10 px-3 py-1 text-[11px] font-semibold uppercase tracking-[0.14em] text-emerald-300">
                <Shield className="h-3.5 w-3.5" />
                Project document hub
              </span>
              <h1 className="text-3xl font-semibold tracking-tight text-foreground">Project documents and handoff notes</h1>
              <p className="text-sm leading-relaxed text-muted-foreground">
                This page only shows project context for your current assignment: scope, role guide, handoff notes, and next references.
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-4 border-t border-border p-6 lg:grid-cols-3">
            <TrustSignal title="Project scope" detail="What the project owns, which systems are involved, and why the work matters." />
            <TrustSignal title="Role guide" detail="The reference material for your assigned role and first project responsibilities." />
            <TrustSignal title="Handoff notes" detail="Latest completed work, open blockers, and next task context from the project team." />
          </div>
        </section>

        <div className="grid grid-cols-1 gap-6 xl:grid-cols-[minmax(0,1fr)_minmax(0,1fr)]">
          <ProjectDocumentPack />
          <div className="glass-card rounded-md p-5">
            <h3 className="text-sm font-semibold text-foreground">Current assignment context</h3>
            <div className="mt-4 space-y-3">
              <ProjectInfoRow label="Project" value="Banking API Platform" />
              <ProjectInfoRow label="Role focus" value="Backend integration, auth flow, and API validation" />
              <ProjectInfoRow label="Latest handoff" value="Auth endpoints are complete. Evaluation module is waiting for review." />
              <ProjectInfoRow label="Next reference" value="Review the API schema and performance testing notes before starting new tasks." />
            </div>
          </div>
        </div>
      </div>
    </PageWrapper>
  );
}

function ProjectInfoRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-border bg-secondary/40 p-3">
      <p className="text-[11px] font-semibold uppercase tracking-[0.12em] text-muted-foreground">{label}</p>
      <p className="mt-1 text-sm leading-relaxed text-foreground">{value}</p>
    </div>
  );
}

function DocCard({ doc }: { doc: DocumentRecord }) {
  const [open, setOpen] = useState(false);
  const label = DOC_TYPES.find((t) => t.value === doc.document_type)?.label ?? doc.document_type;
  const meta = STATUS_META[doc.status] ?? STATUS_META.pending;

  let extracted: Record<string, unknown> = {};
  try { extracted = JSON.parse(doc.extracted_data_json || "{}"); } catch {}
  let flags: string[] = [];
  try { flags = JSON.parse(doc.fraud_flags_json || "[]"); } catch {}

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-card rounded-md border border-border p-5 space-y-4"
    >
      <div className="flex items-start justify-between gap-3">
        <div className="flex items-start gap-3">
          <div className="rounded-md bg-primary/10 p-2 text-amber-700">
            <FileCheck size={16} />
          </div>
          <div className="space-y-1">
            <p className="text-sm font-semibold text-foreground">{label}</p>
            <p className="text-xs text-muted-foreground">{doc.filename}</p>
          </div>
        </div>
        <span className={cn("inline-flex items-center gap-1 rounded-full border px-2.5 py-1 text-xs font-medium", meta.card, meta.color)}>
          <meta.Icon size={12} />
          {meta.label}
        </span>
      </div>

      {doc.ai_summary && (
        <div className="rounded-md border border-border bg-secondary/50 p-3">
          <p className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.12em] text-amber-700">
            <Sparkles className="h-3.5 w-3.5" />
            Document summary
          </p>
          <p className="mt-2 text-sm leading-relaxed text-muted-foreground">{doc.ai_summary}</p>
        </div>
      )}

      {flags.length > 0 && (
        <div className="space-y-1 rounded-md border border-red-500/20 bg-red-500/6 p-3 text-xs text-red-300">
          <p className="font-semibold uppercase tracking-[0.12em]">Action requested</p>
          {flags.map((flag, i) => <p key={i}>{flag}</p>)}
        </div>
      )}

      {Object.keys(extracted).length > 0 && (
        <>
          <button onClick={() => setOpen((value) => !value)} className="flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground">
            {open ? <ChevronUp size={11} /> : <ChevronDown size={11} />}
            {open ? "Hide" : "Show"} extracted details
          </button>
          <AnimatePresence>
            {open && (
              <motion.div initial={{ height: 0 }} animate={{ height: "auto" }} exit={{ height: 0 }} className="overflow-hidden">
                <div className="grid grid-cols-1 gap-2 rounded-md border border-border bg-secondary/40 p-4 sm:grid-cols-2">
                  {Object.entries(extracted).filter(([, value]) => value != null).map(([key, value]) => (
                    <div key={key} className="space-y-1">
                      <p className="text-[11px] font-semibold uppercase tracking-[0.12em] text-muted-foreground">{key.replace(/_/g, " ")}</p>
                      <p className="text-sm text-foreground">{Array.isArray(value) ? value.join(", ") : String(value)}</p>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </>
      )}
    </motion.div>
  );
}

function ProjectDocumentPack() {
  const docs = [
    { title: "Banking API Platform", detail: "Current project scope, API ownership, and integration map." },
    { title: "Backend onboarding guide", detail: "Service setup, local commands, database notes, and review expectations." },
    { title: "Last handoff notes", detail: "What changed recently, open blockers, and the next task owner." },
  ];

  return (
    <div className="glass-card rounded-md p-5">
      <div>
        <h3 className="text-sm font-semibold text-foreground">Project documents</h3>
        <p className="mt-1 text-xs text-muted-foreground">
          Role and project context for the employee's current assignment.
        </p>
      </div>
      <div className="mt-4 space-y-3">
        {docs.map((doc) => (
          <div key={doc.title} className="rounded-md border border-border bg-secondary/40 p-3">
            <p className="text-sm font-medium text-foreground">{doc.title}</p>
            <p className="mt-1 text-xs leading-relaxed text-muted-foreground">{doc.detail}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function HrUploadZone() {
  const [type, setType] = useState("aadhaar");
  const [employeeId, setEmployeeId] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [drag, setDrag] = useState(false);
  const ref = useRef<HTMLInputElement>(null);
  const qc = useQueryClient();
  const { data: employees = [] } = useQuery({
    queryKey: ["document-upload-employees"],
    queryFn: () => apiClient<EmployeeRecipient[]>("/notifications/employees"),
  });

  const selectedEmployeeId = employeeId || employees[0]?.id || "";
  const upload = useMutation({
    mutationFn: async () => {
      if (!file || !selectedEmployeeId) throw new Error("Missing file or employee");
      const fd = new FormData();
      fd.append("document_type", type);
      fd.append("employee_id", selectedEmployeeId);
      fd.append("file", file);
      const token = localStorage.getItem("synapwork_token");
      const res = await fetch("/api/v1/documents/upload", {
        method: "POST",
        headers: { Authorization: `Bearer ${token}` },
        body: fd,
      });
      if (!res.ok) throw new Error("Upload failed");
    },
    onSuccess: () => {
      setFile(null);
      void qc.invalidateQueries({ queryKey: ["my-docs"] });
    },
  });

  return (
    <div className="glass-card rounded-md p-5 space-y-4">
      <div>
        <h3 className="text-sm font-semibold text-foreground">Upload employee document</h3>
        <p className="mt-1 text-xs text-muted-foreground">
          HR can attach onboarding evidence to the selected employee record.
        </p>
      </div>

      <label className="space-y-2 block">
        <span className="text-xs font-medium text-muted-foreground">Employee</span>
        <select
          value={selectedEmployeeId}
          onChange={(e) => setEmployeeId(e.target.value)}
          className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-primary"
        >
          {employees.map((employee) => (
            <option key={employee.id} value={employee.id}>
              {employee.full_name ?? employee.email} - {employee.job_title ?? "Employee"}
            </option>
          ))}
        </select>
      </label>

      <label className="space-y-2 block">
        <span className="text-xs font-medium text-muted-foreground">Document type</span>
        <select
          value={type}
          onChange={(e) => setType(e.target.value)}
          className="w-full rounded-lg border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-primary"
        >
          {DOC_TYPES.map((t) => <option key={t.value} value={t.value}>{t.label}{t.required ? " *" : ""}</option>)}
        </select>
      </label>

      <div
        className={cn(
          "cursor-pointer rounded-md border-2 border-dashed p-6 text-center transition-colors",
          drag ? "border-primary bg-primary/5" : "border-border hover:border-primary/40",
        )}
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); setFile(e.dataTransfer.files[0] ?? null); }}
        onClick={() => ref.current?.click()}
      >
        <input ref={ref} type="file" className="hidden" accept=".pdf,.jpg,.jpeg,.png" onChange={(e) => setFile(e.target.files?.[0] ?? null)} />
        {file ? (
          <p className="text-sm font-medium text-primary">{file.name}</p>
        ) : (
          <>
            <Upload size={22} className="mx-auto mb-2 text-muted-foreground" />
            <p className="text-xs text-muted-foreground">Drop PDF or image, or click to browse</p>
          </>
        )}
      </div>

      {upload.isError && <p className="text-xs text-red-300">Upload failed. Please try again.</p>}
      {upload.isSuccess && <p className="text-xs text-emerald-300">Document added to the employee record.</p>}

      <button
        onClick={() => upload.mutate()}
        disabled={!file || !selectedEmployeeId || upload.isPending}
        className="flex w-full items-center justify-center gap-2 rounded-lg bg-primary py-2.5 text-sm font-medium text-primary-foreground transition hover:opacity-90 disabled:opacity-40"
      >
        {upload.isPending ? (
          <>
            <RefreshCw size={13} className="animate-spin" />
            Uploading...
          </>
        ) : (
          <>
            <Upload size={13} />
            Upload for employee
          </>
        )}
      </button>
    </div>
  );
}

function DocStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="rounded-md border border-border bg-secondary/50 px-4 py-3 text-right">
      <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-muted-foreground">{label}</p>
      <p className="mt-2 text-2xl font-semibold tracking-tight text-foreground">{value}</p>
    </div>
  );
}

function TrustSignal({ title, detail }: { title: string; detail: string }) {
  return (
    <div className="rounded-md border border-border bg-secondary/40 p-4">
      <p className="text-sm font-semibold text-foreground">{title}</p>
      <p className="mt-2 text-xs leading-relaxed text-muted-foreground">{detail}</p>
    </div>
  );
}

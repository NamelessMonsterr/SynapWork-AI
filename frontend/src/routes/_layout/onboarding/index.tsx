import { useEffect, useRef, useState } from "react";
import { useMutation, useQuery } from "@tanstack/react-query";
import { createFileRoute } from "@tanstack/react-router";
import {
  Bot,
  BriefcaseBusiness,
  CheckCircle2,
  ChevronRight,
  Clock3,
  MessageSquare,
  Send,
  Sparkles,
  Target,
  User,
} from "lucide-react";

import { apiClient } from "@/lib/api";
import { cn } from "@/lib/utils";
import { RoleGate } from "@/components/common/RoleGate";

export const Route = createFileRoute("/_layout/onboarding/")({
  component: () => (
    <RoleGate allowed={["admin", "manager"]}>
      <OnboardingPage />
    </RoleGate>
  ),
});

type Step = "welcome" | "skills" | "experience" | "processing" | "roadmap";
type ExperienceLevel = "junior" | "mid" | "senior";

interface ChatMsg {
  from: "ai" | "user";
  text: string;
  sources?: string[];
}

interface OnboardingSession {
  id: string;
  user_id: string;
  status: string;
  created_at: string;
  completed_at: string | null;
  total_steps: number;
  completed_steps: number;
}

interface OnboardingPlan {
  session: OnboardingSession;
  assessment: {
    id: string;
    session_id: string;
    identified_skills_json: string;
    learning_paths_json: string;
    readiness_score: number;
    created_at: string;
  };
  roadmap_items: string[];
  project_context: {
    project_id: string | null;
    project_name: string;
    fit_percent: number;
    team: string | null;
    department: string | null;
    required_skills: string[];
    strengths: string[];
    gaps: string[];
    rationale: string;
  } | null;
  project_tasks: Array<{
    title: string;
    description: string;
    expected_hours: number;
    due_day: number;
    priority: string;
    merit_signal: string;
  }>;
}

const SKILL_OPTIONS = [
  "Python",
  "TypeScript",
  "React",
  "FastAPI",
  "PostgreSQL",
  "System Design",
  "Product Management",
  "UX Design",
  "Data Analysis",
  "DevOps",
];

const FALLBACK_ROADMAPS: Record<string, string[]> = {
  engineer: [
    "Complete SynapWork platform orientation (Day 1-2)",
    "Set up local dev environment and access requests (Day 3)",
    "Review service architecture and team standards with your onboarding buddy (Week 1)",
    "Ship one scoped starter fix with code review support (Week 2)",
    "Join sprint planning and team rituals independently (Week 3)",
    "Deliver your first production-ready feature slice (Month 1)",
  ],
  product: [
    "Complete role orientation and stakeholder introductions (Day 1-2)",
    "Review roadmap, OKRs, and active discovery notes (Day 3)",
    "Shadow customer and internal onboarding sessions (Week 1)",
    "Draft your first scoped product brief with manager feedback (Week 2)",
    "Run one prioritization discussion with engineering and design (Week 3)",
    "Own one roadmap update and status readout (Month 1)",
  ],
  designer: [
    "Review the design system and handoff conventions (Day 1-2)",
    "Audit the onboarding journey and capture UX gaps (Day 3)",
    "Join critique and research review sessions (Week 1)",
    "Ship one guided improvement to an existing flow (Week 2)",
    "Validate design updates with stakeholders and users (Week 3)",
    "Own one polished production handoff (Month 1)",
  ],
};

function normalizeRole(role: string) {
  const value = role.trim().toLowerCase();
  if (value.includes("product")) return "product";
  if (value.includes("design")) return "designer";
  return "engineer";
}

function AIChatPanel({ role }: { role: string }) {
  const [input, setInput] = useState("");
  const [messages, setMessages] = useState<ChatMsg[]>([
    {
      from: "ai",
      text: "I'm your AI onboarding assistant. Ask me anything about leave policy, IT setup, code standards, or onboarding expectations.",
    },
  ]);
  const bottomRef = useRef<HTMLDivElement>(null);

  const chat = useMutation({
    mutationFn: (message: string) =>
      apiClient<{ reply: string; sources: string[] }>("/onboarding/chat", {
        method: "POST",
        body: JSON.stringify({ message, role }),
      }),
    onSuccess: (data) => {
      setMessages((prev) => [
        ...prev,
        { from: "ai", text: data.reply, sources: data.sources },
      ]);
    },
    onError: () => {
      setMessages((prev) => [
        ...prev,
        {
          from: "ai",
          text: "I could not process that right now. Please try again in a moment.",
        },
      ]);
    },
  });

  function send() {
    const message = input.trim();
    if (!message || chat.isPending) return;
    setMessages((prev) => [...prev, { from: "user", text: message }]);
    setInput("");
    chat.mutate(message);
  }

  useEffect(() => {
    bottomRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, chat.isPending]);

  const quickQuestions = [
    "What is the leave policy?",
    "How do I get GitHub access?",
    "When is salary credited?",
    "How does performance review work?",
  ];

  return (
    <div className="glass-card overflow-hidden">
      <div className="flex items-center gap-3 border-b border-border bg-primary/5 px-5 py-3.5">
        <div className="flex h-8 w-8 items-center justify-center rounded-md border border-primary/25 bg-secondary">
          <MessageSquare className="h-4 w-4 text-white" />
        </div>
        <div>
          <p className="text-sm font-semibold">Ask Your AI Assistant</p>
          <p className="text-xs text-muted-foreground">
            Powered by company knowledge base plus Groq
          </p>
        </div>
        <span className="ml-auto flex items-center gap-1.5 text-xs text-emerald-400">
          <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
          RAG Active
        </span>
      </div>

      <div className="flex flex-wrap gap-1.5 px-4 pt-3">
        {quickQuestions.map((question) => (
          <button
            key={question}
            onClick={() => {
              if (chat.isPending) return;
              setMessages((prev) => [...prev, { from: "user", text: question }]);
              chat.mutate(question);
            }}
            disabled={chat.isPending}
            className="rounded-full border border-border px-2.5 py-1 text-xs text-muted-foreground transition-colors hover:border-primary/50 hover:text-primary disabled:opacity-50"
          >
            {question}
          </button>
        ))}
      </div>

      <div className="max-h-72 space-y-3 overflow-y-auto p-4">
        {messages.map((message, index) => (
          <div
            key={`${message.from}-${index}`}
            className={cn("flex gap-2.5", message.from === "user" && "flex-row-reverse")}
          >
            <div
              className={cn(
                "mt-0.5 flex h-7 w-7 flex-shrink-0 items-center justify-center rounded-full",
                message.from === "ai" ? "bg-primary/10" : "bg-muted",
              )}
            >
              {message.from === "ai" ? (
                <Bot className="h-3.5 w-3.5 text-amber-700" />
              ) : (
                <User className="h-3.5 w-3.5 text-muted-foreground" />
              )}
            </div>
            <div className="max-w-[85%] space-y-1">
              <div
                className={cn(
                  "whitespace-pre-wrap rounded-md px-4 py-2.5 text-sm leading-relaxed",
                  message.from === "ai"
                    ? "rounded-tl-none bg-muted/60 text-foreground"
                    : "rounded-tr-none bg-primary text-white",
                )}
              >
                {message.text}
              </div>
              {message.sources && message.sources.length > 0 && (
                <p className="px-1 text-[10px] text-muted-foreground">
                  Source: {message.sources.join(", ")}
                </p>
              )}
            </div>
          </div>
        ))}
        {chat.isPending && (
          <div className="flex gap-2.5">
            <div className="flex h-7 w-7 items-center justify-center rounded-full bg-primary/10">
              <Bot className="h-3.5 w-3.5 text-amber-700" />
            </div>
            <div className="flex gap-1 rounded-md rounded-tl-none bg-muted/60 px-4 py-3">
              {[0, 1, 2].map((index) => (
                <span
                  key={index}
                  className="h-2 w-2 rounded-full bg-primary animate-bounce"
                  style={{ animationDelay: `${index * 0.15}s` }}
                />
              ))}
            </div>
          </div>
        )}
        <div ref={bottomRef} />
      </div>

      <div className="flex gap-2 border-t border-border p-3">
        <input
          value={input}
          onChange={(event) => setInput(event.target.value)}
          onKeyDown={(event) => {
            if (event.key === "Enter" && !event.shiftKey) {
              event.preventDefault();
              send();
            }
          }}
          placeholder="Ask anything about onboarding..."
          className="flex-1 rounded-lg border border-border bg-background px-3 py-2 text-sm focus:outline-none focus:ring-1 focus:ring-primary"
        />
        <button
          onClick={send}
          disabled={!input.trim() || chat.isPending}
          className="rounded-lg bg-primary p-2.5 text-primary-foreground transition hover:opacity-90 disabled:opacity-40"
        >
          <Send size={14} />
        </button>
      </div>
    </div>
  );
}

function OnboardingPage() {
  const [step, setStep] = useState<Step>("welcome");
  const [selectedSkills, setSelectedSkills] = useState<string[]>([]);
  const [role, setRole] = useState("engineer");
  const [roadmap, setRoadmap] = useState<string[]>([]);
  const [projectContext, setProjectContext] = useState<OnboardingPlan["project_context"]>(null);
  const [projectTasks, setProjectTasks] = useState<OnboardingPlan["project_tasks"]>([]);
  const [messages, setMessages] = useState<ChatMsg[]>([
    {
      from: "ai",
      text: "Hi. I'm your onboarding guide. I will personalize your first 30 days. What is your primary role?",
    },
  ]);

  const { data: existingSession } = useQuery({
    queryKey: ["onboarding-session"],
    queryFn: () => apiClient<OnboardingSession | null>("/onboarding/sessions/me"),
  });

  const startSession = useMutation({
    mutationFn: () =>
      apiClient<OnboardingSession>("/onboarding/sessions", {
        method: "POST",
      }),
  });

  const generatePlan = useMutation({
    mutationFn: ({
      sessionId,
      payload,
    }: {
      sessionId: string;
      payload: { role: string; skills: string[]; experience_level: ExperienceLevel };
    }) =>
      apiClient<OnboardingPlan>(`/onboarding/sessions/${sessionId}/assessment`, {
        method: "POST",
        body: JSON.stringify(payload),
      }),
    onSuccess: (data) => {
      setRoadmap(data.roadmap_items);
      setProjectContext(data.project_context);
      setProjectTasks(data.project_tasks ?? []);
      setStep("roadmap");
      addMessage(
        "ai",
        data.project_context
          ? `Done. I matched this role to ${data.project_context.project_name} at ${data.project_context.fit_percent}% fit and generated first-week project tasks.`
          : `Done. Your 30-day roadmap is ready with a readiness score of ${Math.round(
              data.assessment.readiness_score * 100,
            )}%.`,
      );
    },
    onError: () => {
      const fallback = FALLBACK_ROADMAPS[normalizeRole(role)] ?? FALLBACK_ROADMAPS.engineer;
      setRoadmap(fallback);
      setProjectContext(null);
      setProjectTasks([]);
      setStep("roadmap");
      addMessage(
        "ai",
        "I could not save your onboarding profile right now, so I generated a local fallback roadmap for the demo.",
      );
    },
  });

  function addMessage(from: "ai" | "user", text: string) {
    setMessages((prev) => [...prev, { from, text }]);
  }

  function handleRoleSelect(nextRole: string) {
    setRole(nextRole);
    addMessage("user", `I'm joining as a ${nextRole}.`);
    window.setTimeout(() => {
      addMessage("ai", "Good. Select the skills you already bring so I can tailor the ramp-up.");
      setStep("skills");
    }, 400);
  }

  function handleSkillsDone() {
    addMessage(
      "user",
      `I know: ${selectedSkills.slice(0, 3).join(", ")}${
        selectedSkills.length > 3 ? ` and ${selectedSkills.length - 3} more` : ""
      }.`,
    );
    window.setTimeout(() => {
      addMessage("ai", "How would you describe your experience level?");
      setStep("experience");
    }, 400);
  }

  async function handleExperience(level: ExperienceLevel) {
    addMessage("user", `I'm ${level}-level.`);
    setStep("processing");
    addMessage("ai", "Analyzing your role, skills, project fit, and current delivery context...");

    let sessionId = existingSession?.id;
    if (!sessionId) {
      const session = await startSession.mutateAsync();
      sessionId = session.id;
    }

    generatePlan.mutate({
      sessionId,
      payload: {
        role,
        skills: selectedSkills,
        experience_level: level,
      },
    });
  }

  const isBusy = startSession.isPending || generatePlan.isPending;

  return (
    <div className="mx-auto w-full max-w-3xl space-y-6">
      <div className="mx-auto max-w-2xl text-center">
        <div>
          <h1 className="section-title">AI Onboarding Guide</h1>
          <p className="section-subtitle">
            Personalized onboarding with structured skill outputs only. No raw conversation transcript is stored.
          </p>
        </div>
      </div>

      <div className="flex items-center justify-center gap-2">
        {(["welcome", "skills", "experience", "roadmap"] as const).map((item, index) => (
          <div key={item} className="flex items-center gap-2">
            <div
              className={cn(
                "flex h-6 w-6 items-center justify-center rounded-full text-[10px] font-bold transition-all",
                ["welcome", "skills", "experience", "processing", "roadmap"].indexOf(step) >= index
                  ? "bg-primary text-white"
                  : "bg-muted text-muted-foreground",
              )}
            >
              {index + 1}
            </div>
            {index < 3 && (
              <div
                className={cn(
                  "h-0.5 w-12 flex-1 transition-all",
                  ["welcome", "skills", "experience", "processing", "roadmap"].indexOf(step) > index
                    ? "bg-primary"
                    : "bg-muted",
                )}
              />
            )}
          </div>
        ))}
      </div>

      <div className="space-y-5">
          <div className="glass-card overflow-hidden">
            <div className="flex items-center gap-3 border-b border-border bg-primary/5 px-5 py-4">
              <div className="flex h-9 w-9 items-center justify-center rounded-md border border-primary/25 bg-secondary">
                <Bot className="h-4 w-4 text-white" />
              </div>
              <div>
                <p className="text-sm font-semibold">SynapWork AI Guide</p>
                <p className="flex items-center gap-1.5 text-xs text-muted-foreground">
                  <span className="h-1.5 w-1.5 rounded-full bg-emerald-500 animate-pulse" />
                  {step === "processing" ? "Generating roadmap..." : "Active"}
                </p>
              </div>
            </div>

            <div className="max-h-80 space-y-4 overflow-y-auto p-5">
              {messages.map((message, index) => (
                <div
                  key={`${message.from}-${index}`}
                  className={cn("flex gap-3", message.from === "user" && "flex-row-reverse")}
                >
                  <div
                    className={cn(
                      "flex h-7 w-7 flex-shrink-0 items-center justify-center rounded-full",
                      message.from === "ai" ? "bg-primary/10" : "bg-muted",
                    )}
                  >
                    {message.from === "ai" ? (
                      <Bot className="h-3.5 w-3.5 text-amber-700" />
                    ) : (
                      <User className="h-3.5 w-3.5 text-muted-foreground" />
                    )}
                  </div>
                  <div
                    className={cn(
                      "max-w-[76%] rounded-md px-4 py-2.5 text-sm",
                      message.from === "ai"
                        ? "rounded-tl-none bg-muted/60 text-foreground"
                        : "rounded-tr-none bg-primary text-white",
                    )}
                  >
                    {message.text}
                  </div>
                </div>
              ))}

              {isBusy && step === "processing" && (
                <div className="flex gap-3">
                  <div className="flex h-7 w-7 items-center justify-center rounded-full bg-primary/10">
                    <Bot className="h-3.5 w-3.5 text-amber-700" />
                  </div>
                  <div className="flex gap-1 rounded-md rounded-tl-none bg-muted/60 px-4 py-3">
                    {[0, 1, 2].map((index) => (
                      <span
                        key={index}
                        className="h-2 w-2 rounded-full bg-primary animate-bounce"
                        style={{ animationDelay: `${index * 0.15}s` }}
                      />
                    ))}
                  </div>
                </div>
              )}
            </div>

            <div className="border-t border-border p-4">
              {step === "welcome" && (
                <div className="flex flex-wrap gap-2">
                  {["engineer", "product", "designer"].map((item) => (
                    <button
                      key={item}
                      onClick={() => handleRoleSelect(item)}
                      className="rounded-lg bg-primary/10 px-4 py-2 text-sm font-medium capitalize text-amber-700 transition-all hover:bg-primary hover:text-white"
                    >
                      {item}
                    </button>
                  ))}
                </div>
              )}

              {step === "skills" && (
                <div className="space-y-3">
                  <div className="flex flex-wrap gap-2">
                    {SKILL_OPTIONS.map((skill) => (
                      <button
                        key={skill}
                        onClick={() =>
                          setSelectedSkills((prev) =>
                            prev.includes(skill)
                              ? prev.filter((item) => item !== skill)
                              : [...prev, skill],
                          )
                        }
                        className={cn(
                          "rounded-lg border px-3 py-1.5 text-xs font-medium transition-all",
                          selectedSkills.includes(skill)
                            ? "border-primary bg-primary text-white"
                            : "border-border text-muted-foreground hover:border-primary/50",
                        )}
                      >
                        {skill}
                      </button>
                    ))}
                  </div>
                  <button
                    onClick={handleSkillsDone}
                    disabled={selectedSkills.length === 0}
                    className="flex items-center gap-2 rounded-lg bg-primary px-4 py-2 text-sm font-medium text-white transition-opacity hover:opacity-90 disabled:opacity-50"
                  >
                    Continue <ChevronRight className="h-4 w-4" />
                  </button>
                </div>
              )}

              {step === "experience" && (
                <div className="flex gap-2">
                  {(["junior", "mid", "senior"] as const).map((level) => (
                    <button
                      key={level}
                      onClick={() => handleExperience(level)}
                      className="rounded-lg bg-primary/10 px-4 py-2 text-sm font-medium capitalize text-amber-700 transition-all hover:bg-primary hover:text-white"
                    >
                      {level}
                    </button>
                  ))}
                </div>
              )}

              {step === "processing" && (
                <p className="text-xs text-muted-foreground">
                  Saving your onboarding profile and generating project-aware tasks from role, fit, gaps, and expected effort.
                </p>
              )}

              {step === "roadmap" && (
                <p className="text-xs text-muted-foreground">
                  Your project-aware onboarding tasks are ready below. HR can assign these into Workflows with expected hours for merit tracking.
                </p>
              )}
            </div>
          </div>

          {step === "roadmap" && (
            <div className="glass-card animate-fade-in space-y-4 p-6">
              <div className="flex items-center gap-2">
                <Sparkles className="h-5 w-5 text-amber-700" />
                <h2 className="text-base font-semibold">Project-Aware Onboarding Plan</h2>
              </div>
              {projectContext && (
                <div className="rounded-md border border-border bg-secondary/40 p-4">
                  <div className="flex flex-col gap-3 md:flex-row md:items-start md:justify-between">
                    <div>
                      <p className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.12em] text-muted-foreground">
                        <BriefcaseBusiness className="h-3.5 w-3.5 text-amber-700" />
                        Best project context
                      </p>
                      <h3 className="mt-2 text-lg font-semibold text-foreground">{projectContext.project_name}</h3>
                      <p className="mt-1 text-sm leading-6 text-muted-foreground">{projectContext.rationale}</p>
                    </div>
                    <div className="rounded-md border border-border bg-card px-4 py-3 text-right">
                      <p className="font-mono text-2xl font-semibold text-foreground">{projectContext.fit_percent}%</p>
                      <p className="text-[11px] uppercase tracking-[0.14em] text-muted-foreground">Fit</p>
                    </div>
                  </div>
                  <div className="mt-4 grid gap-3 md:grid-cols-2">
                    <SkillList title="Matched strengths" items={projectContext.strengths} empty="No direct matches yet" />
                    <SkillList title="Skill gaps to close" items={projectContext.gaps} empty="No major gaps detected" />
                  </div>
                </div>
              )}
              <div className="space-y-3">
                {roadmap.map((item, index) => (
                  <div key={`${item}-${index}`} className="flex items-start gap-3">
                    <div className="mt-0.5 flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-full bg-primary/10">
                      <CheckCircle2 className="h-3.5 w-3.5 text-amber-700" />
                    </div>
                    <p className="text-sm">{item}</p>
                  </div>
                ))}
              </div>
              {projectTasks.length > 0 && (
                <div className="space-y-3 border-t border-border pt-4">
                  <div>
                    <p className="flex items-center gap-2 text-xs font-semibold uppercase tracking-[0.12em] text-muted-foreground">
                      <Target className="h-3.5 w-3.5 text-amber-700" />
                      First-week generated tasks
                    </p>
                    <p className="mt-1 text-xs text-muted-foreground">
                      These tasks are based on project fit, role, skill gaps, and merit evidence. HR remains the final assignment authority.
                    </p>
                  </div>
                  <div className="grid gap-3 md:grid-cols-2">
                    {projectTasks.map((task) => (
                      <div key={`${task.title}-${task.due_day}`} className="rounded-md border border-border bg-card p-4">
                        <div className="flex items-start justify-between gap-3">
                          <div>
                            <p className="text-sm font-semibold text-foreground">{task.title}</p>
                            <p className="mt-1 text-xs leading-5 text-muted-foreground">{task.description}</p>
                          </div>
                          <span className="rounded-sm bg-primary/25 px-2 py-1 text-[10px] font-semibold uppercase text-foreground">
                            {task.priority}
                          </span>
                        </div>
                        <div className="mt-4 flex flex-wrap gap-2 text-[11px] text-muted-foreground">
                          <span className="inline-flex items-center gap-1 rounded-sm border border-border bg-secondary px-2 py-1">
                            <Clock3 className="h-3 w-3" />
                            {task.expected_hours}h expected
                          </span>
                          <span className="rounded-sm border border-border bg-secondary px-2 py-1">
                            Day {task.due_day}
                          </span>
                          <span className="rounded-sm border border-border bg-secondary px-2 py-1">
                            {task.merit_signal}
                          </span>
                        </div>
                      </div>
                    ))}
                  </div>
                </div>
              )}
              <div className="border-t border-border pt-2">
                <p className="text-xs text-muted-foreground">
                  Privacy note: only structured role, skill, project-fit, and task evidence is used. No raw conversation transcript is stored.
                </p>
              </div>
            </div>
          )}
        {step !== "welcome" && (
          <div className="space-y-2">
            <p className="px-1 text-xs font-medium uppercase tracking-wider text-muted-foreground">
              Company Knowledge Assistant
            </p>
            <AIChatPanel role={role} />
          </div>
        )}
      </div>
    </div>
  );
}

function SkillList({ title, items, empty }: { title: string; items: string[]; empty: string }) {
  return (
    <div>
      <p className="text-xs font-semibold uppercase tracking-[0.12em] text-muted-foreground">{title}</p>
      <div className="mt-2 flex flex-wrap gap-1.5">
        {(items.length ? items : [empty]).map((item) => (
          <span key={item} className="rounded-sm border border-border bg-card px-2 py-1 text-xs text-muted-foreground">
            {item}
          </span>
        ))}
      </div>
    </div>
  );
}

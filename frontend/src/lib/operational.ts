export type FailureCategory =
  | "CONFIG_ERROR"
  | "DATABASE_UNAVAILABLE"
  | "MIGRATION_OUTDATED"
  | "SEED_INVALID"
  | "OPTIONAL_SERVICE_DEGRADED"
  | "FRONTEND_BUILD_MISMATCH";

export type Severity = "info" | "warning" | "error";
export type BootstrapPhase =
  | "config_validation"
  | "database_validation"
  | "migration_validation"
  | "seed_validation"
  | "optional_services";
export type PhaseStatus = "passed" | "degraded" | "failed";
export type SystemState = "ready" | "degraded" | "failed";

export interface OperationalEvent {
  phase: BootstrapPhase;
  status: PhaseStatus;
  category: FailureCategory | null;
  severity: Severity;
  detail: string;
  impact: string | null;
  remediation: string | null;
  contract_version: string;
}

export interface BootstrapReport {
  state: SystemState;
  environment: string;
  demo_mode: boolean;
  ai_mode: string;
  events: OperationalEvent[];
  degraded_services: string[];
}

export interface ReadinessPublic {
  contract_version: string;
  state: SystemState;
  ready: boolean;
  degraded: boolean;
  report: BootstrapReport;
}

export interface HealthConfigPublic {
  contract_version: string;
  environment: string;
  demo_mode: boolean;
  allow_degraded_ai: boolean;
  ai_mode: string;
  degraded_services: string[];
}

export interface ClientOperationalState {
  state: SystemState;
  title: string;
  message: string;
  impact: string | null;
  remediation: string | null;
  category: FailureCategory | null;
  environment: string;
  demoMode: boolean;
  degradedServices: string[];
  raw: ReadinessPublic;
}

export interface OperationalTransitionDecision {
  previousState: SystemState | null;
  nextState: SystemState;
  downgraded: boolean;
  recovered: boolean;
  refreshPending: boolean;
}

let currentOperationalEpoch = 0;

export function operationalSeverityRank(state: SystemState) {
  switch (state) {
    case "ready":
      return 0;
    case "degraded":
      return 1;
    case "failed":
      return 2;
  }
}

export function isOperationalQueryKey(queryKey: readonly unknown[]) {
  const head = queryKey[0];
  return head === "operational-state" || head === "operational-config";
}

export function classifyOperationalTransition(
  previousState: SystemState | null,
  nextState: SystemState,
): OperationalTransitionDecision {
  if (!previousState) {
    return {
      previousState,
      nextState,
      downgraded: false,
      recovered: false,
      refreshPending: false,
    };
  }

  const previousRank = operationalSeverityRank(previousState);
  const nextRank = operationalSeverityRank(nextState);
  const downgraded = nextRank > previousRank;
  const recovered = nextRank < previousRank;

  return {
    previousState,
    nextState,
    downgraded,
    recovered,
    refreshPending: downgraded && nextState === "degraded",
  };
}

export function getOperationalEpoch() {
  return currentOperationalEpoch;
}

export function advanceOperationalEpoch() {
  currentOperationalEpoch += 1;
  return currentOperationalEpoch;
}

function firstRelevantEvent(events: OperationalEvent[], state: SystemState) {
  const direct = events.find((event) =>
    state === "failed" ? event.status === "failed" : event.status === "degraded",
  );
  return direct ?? events[events.length - 1] ?? null;
}

export function mapOperationalState(data: ReadinessPublic): ClientOperationalState {
  const event = firstRelevantEvent(data.report.events, data.state);

  if (data.state === "ready") {
    return {
      state: "ready",
      title: "System ready",
      message: "Core platform services are available and validated.",
      impact: null,
      remediation: null,
      category: null,
      environment: data.report.environment,
      demoMode: data.report.demo_mode,
      degradedServices: data.report.degraded_services,
      raw: data,
    };
  }

  if (data.state === "degraded") {
    return {
      state: "degraded",
      title: event?.category === "OPTIONAL_SERVICE_DEGRADED"
        ? "Service degraded"
        : "Platform degraded",
      message: event?.detail ?? "The platform is running with reduced capability.",
      impact: event?.impact ?? "Some non-core capabilities are unavailable.",
      remediation: event?.remediation,
      category: event?.category ?? null,
      environment: data.report.environment,
      demoMode: data.report.demo_mode,
      degradedServices: data.report.degraded_services,
      raw: data,
    };
  }

  return {
    state: "failed",
    title: "System unavailable",
    message: event?.detail ?? "The platform is not in a usable state.",
    impact: event?.impact ?? "Core flows cannot be trusted until the failure is resolved.",
    remediation: event?.remediation ?? "Resolve the startup failure and reload the application.",
    category: event?.category ?? null,
    environment: data.report.environment,
    demoMode: data.report.demo_mode,
    degradedServices: data.report.degraded_services,
    raw: data,
  };
}

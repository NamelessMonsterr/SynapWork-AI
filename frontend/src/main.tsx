import React from "react";
import ReactDOM from "react-dom/client";
import { RouterProvider, createRouter } from "@tanstack/react-router";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import {
  getOperationalEpoch,
  isOperationalQueryKey,
} from "@/lib/operational";
import { routeTree } from "./routeTree.gen";
import "./index.css";

// NOTE: Dark mode init is handled by a sync script in index.html <head>
// to prevent flash-of-wrong-theme. Do NOT duplicate it here.

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 1000 * 60 * 3,  // 3 min
      retry: false,
      refetchOnWindowFocus: false,
    },
  },
});

queryClient.setQueryDefaults(["operational-state"], {
  staleTime: 0,
  gcTime: 1000 * 30,
  retry: false,
  refetchOnWindowFocus: true,
  refetchInterval: 15000,
});

queryClient.setQueryDefaults(["operational-config"], {
  staleTime: 0,
  gcTime: 1000 * 30,
  retry: false,
  refetchOnWindowFocus: true,
  refetchInterval: 30000,
});

const queryFetchEpochs = new WeakMap<object, number>();
const queryFetchStatuses = new WeakMap<object, string>();

queryClient.getQueryCache().subscribe((event) => {
  if (!event.query) return;

  const { query } = event;
  const queryKey = query.queryKey;
  const currentFetchStatus = query.state.fetchStatus;
  const previousFetchStatus = queryFetchStatuses.get(query) ?? "idle";

  if (currentFetchStatus === "fetching" && previousFetchStatus !== "fetching") {
    queryFetchEpochs.set(query, getOperationalEpoch());
  }

  queryFetchStatuses.set(query, currentFetchStatus);

  console.info("[query-lifecycle]", {
    timestamp: new Date().toISOString(),
    eventType: event.type,
    epoch: getOperationalEpoch(),
    birthEpoch: queryFetchEpochs.get(query) ?? null,
    queryKey,
    operationalQuery: isOperationalQueryKey(queryKey),
    status: query.state.status,
    fetchStatus: currentFetchStatus,
    dataUpdatedAt: query.state.dataUpdatedAt,
    errorUpdatedAt: query.state.errorUpdatedAt,
    observerCount: query.getObserversCount(),
    visible: false,
  });
});

const router = createRouter({
  routeTree,
  context: { queryClient },
  defaultPreload: "intent",
  defaultPreloadStaleTime: 0,
});

declare module "@tanstack/react-router" {
  interface Register { router: typeof router; }
}

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <RouterProvider router={router} />
    </QueryClientProvider>
  </React.StrictMode>
);

import { useQuery } from "@tanstack/react-query";

import { api } from "@/lib/api";
import {
  type ClientOperationalState,
  type HealthConfigPublic,
  type ReadinessPublic,
  mapOperationalState,
} from "@/lib/operational";

export function useOperationalState() {
  return useQuery({
    queryKey: ["operational-state"],
    queryFn: async (): Promise<ClientOperationalState> => {
      const health = await api.get<ReadinessPublic>("/api/v1/utils/health");
      return mapOperationalState(health);
    },
    staleTime: 0,
    gcTime: 1000 * 30,
    retry: false,
    refetchOnWindowFocus: true,
    refetchInterval: 15000,
  });
}

export function useOperationalConfig() {
  return useQuery({
    queryKey: ["operational-config"],
    queryFn: () => api.get<HealthConfigPublic>("/api/v1/utils/health/config"),
    staleTime: 0,
    gcTime: 1000 * 30,
    retry: false,
    refetchOnWindowFocus: true,
    refetchInterval: 30000,
  });
}

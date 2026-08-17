import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import type { RoutePathResponse } from "@/types";

export function useShortestPath(fromBuildingId: number | null, toBuildingId: number | null) {
  return useQuery({
    queryKey: ["shortest-path", fromBuildingId, toBuildingId],
    queryFn: async () => {
      const { data } = await apiClient.get<RoutePathResponse>("/api/routes/shortest-path", {
        params: { from: fromBuildingId, to: toBuildingId },
      });
      return data;
    },
    enabled: fromBuildingId !== null && toBuildingId !== null && fromBuildingId !== toBuildingId,
    retry: false,
  });
}

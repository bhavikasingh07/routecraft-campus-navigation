import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import type { Building, BuildingCategory } from "@/types";

interface BuildingFilters {
  category?: BuildingCategory;
  search?: string;
}

export function useBuildings(filters: BuildingFilters = {}) {
  return useQuery({
    queryKey: ["buildings", filters],
    queryFn: async () => {
      const { data } = await apiClient.get<Building[]>("/api/buildings", {
        params: filters,
      });
      return data;
    },
  });
}

export function useBuilding(buildingId: number | null) {
  return useQuery({
    queryKey: ["building", buildingId],
    queryFn: async () => {
      const { data } = await apiClient.get<Building>(`/api/buildings/${buildingId}`);
      return data;
    },
    enabled: buildingId !== null,
  });
}

import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import type { Resource, ResourceCategory } from "@/types";

interface ResourceFilters {
  category?: ResourceCategory;
  search?: string;
}

export function useResources(filters: ResourceFilters = {}) {
  return useQuery({
    queryKey: ["resources", filters],
    queryFn: async () => {
      const { data } = await apiClient.get<Resource[]>("/api/resources", { params: filters });
      return data;
    },
  });
}

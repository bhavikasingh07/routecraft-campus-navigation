import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import type { EventItem } from "@/types";

interface EventFilters {
  department?: string;
  upcoming_only?: boolean;
}

export function useEvents(filters: EventFilters = {}) {
  return useQuery({
    queryKey: ["events", filters],
    queryFn: async () => {
      const { data } = await apiClient.get<EventItem[]>("/api/events", { params: filters });
      return data;
    },
  });
}

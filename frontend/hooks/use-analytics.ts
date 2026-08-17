import { useQuery } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";

export interface DailyCount {
  date: string;
  count: number;
}

export interface CategoryBreakdown {
  category: string;
  lost_count: number;
  found_count: number;
}

export interface RoomUtilization {
  room_number: string;
  building_name: string;
  booking_count: number;
}

export interface AnalyticsSummary {
  total_users: number;
  active_users_7d: number;
  active_users_30d: number;
  total_bookings: number;
  total_event_registrations: number;
  lost_items_count: number;
  found_items_count: number;
  resolution_rate: number;
  bookings_over_time: DailyCount[];
  event_registrations_over_time: DailyCount[];
  lost_found_by_category: CategoryBreakdown[];
  busiest_classrooms: RoomUtilization[];
}

export function useAnalyticsSummary() {
  return useQuery({
    queryKey: ["analytics-summary"],
    queryFn: async () => {
      const { data } = await apiClient.get<AnalyticsSummary>("/api/analytics/summary");
      return data;
    },
  });
}

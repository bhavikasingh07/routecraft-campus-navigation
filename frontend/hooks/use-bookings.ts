import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import type { Booking } from "@/types";

export function useClassroomSchedule(classroomId: number | null, start?: string, end?: string) {
  return useQuery({
    queryKey: ["classroom-schedule", classroomId, start, end],
    queryFn: async () => {
      const { data } = await apiClient.get<Booking[]>("/api/bookings", {
        params: { classroom_id: classroomId, start, end },
      });
      return data;
    },
    enabled: classroomId !== null,
  });
}

export function useMyBookings() {
  return useQuery({
    queryKey: ["my-bookings"],
    queryFn: async () => {
      const { data } = await apiClient.get<Booking[]>("/api/bookings/me");
      return data;
    },
  });
}

interface BookingCreateInput {
  classroom_id: number;
  start_time: string;
  end_time: string;
  purpose?: string;
}

export function useCreateBooking() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (input: BookingCreateInput) => {
      const { data } = await apiClient.post<Booking>("/api/bookings", input);
      return data;
    },
    onSuccess: (_data, variables) => {
      queryClient.invalidateQueries({ queryKey: ["my-bookings"] });
      queryClient.invalidateQueries({
        queryKey: ["classroom-schedule", variables.classroom_id],
      });
    },
  });
}

export function useCancelBooking() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (bookingId: number) => {
      const { data } = await apiClient.post<Booking>(`/api/bookings/${bookingId}/cancel`);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["my-bookings"] });
      queryClient.invalidateQueries({ queryKey: ["classroom-schedule"] });
    },
  });
}

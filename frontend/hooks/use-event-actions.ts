import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";

export function useMyEventRegistrations() {
  return useQuery({
    queryKey: ["event-registrations"],
    queryFn: async () => {
      const { data } = await apiClient.get<number[]>("/api/events/registrations/me");
      return new Set(data);
    },
  });
}

export function useMyEventFavorites() {
  return useQuery({
    queryKey: ["event-favorites"],
    queryFn: async () => {
      const { data } = await apiClient.get<number[]>("/api/events/favorites/me");
      return new Set(data);
    },
  });
}

export function useToggleRegistration() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      eventId,
      registered,
    }: {
      eventId: number;
      registered: boolean;
    }) => {
      if (registered) {
        await apiClient.post(`/api/events/${eventId}/unregister`);
      } else {
        await apiClient.post(`/api/events/${eventId}/register`);
      }
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["event-registrations"] });
      queryClient.invalidateQueries({ queryKey: ["events"] });
    },
  });
}

export function useToggleEventFavorite() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({
      eventId,
      favorited,
    }: {
      eventId: number;
      favorited: boolean;
    }) => {
      if (favorited) {
        await apiClient.delete(`/api/events/${eventId}/favorite`);
      } else {
        await apiClient.post(`/api/events/${eventId}/favorite`);
      }
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["event-favorites"] });
    },
  });
}

import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import type { ItemStatus, ItemType, LostFoundItem } from "@/types";

interface LostFoundFilters {
  item_type?: ItemType;
  category?: string;
  status_filter?: ItemStatus;
  search?: string;
  date_from?: string;
  date_to?: string;
}

export function useLostFoundItems(filters: LostFoundFilters = {}) {
  return useQuery({
    queryKey: ["lostfound", filters],
    queryFn: async () => {
      const { data } = await apiClient.get<LostFoundItem[]>("/api/lostfound", {
        params: filters,
      });
      return data;
    },
  });
}

export function useLostFoundMatches(itemId: number | null) {
  return useQuery({
    queryKey: ["lostfound-matches", itemId],
    queryFn: async () => {
      const { data } = await apiClient.get<LostFoundItem[]>(
        `/api/lostfound/${itemId}/matches`,
      );
      return data;
    },
    enabled: itemId !== null,
  });
}

interface LostFoundCreateInput {
  item_type: ItemType;
  title: string;
  description?: string;
  category: string;
  location_description?: string;
  event_date: string;
}

export function useCreateLostFoundItem() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (input: LostFoundCreateInput) => {
      const { data } = await apiClient.post<LostFoundItem>("/api/lostfound", input);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lostfound"] });
    },
  });
}

export function useResolveLostFoundItem() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (itemId: number) => {
      const { data } = await apiClient.post<LostFoundItem>(`/api/lostfound/${itemId}/resolve`);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lostfound"] });
    },
  });
}

export function useUploadLostFoundImage() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async ({ itemId, file }: { itemId: number; file: File }) => {
      const formData = new FormData();
      formData.append("file", file);
      const { data } = await apiClient.post<LostFoundItem>(
        `/api/lostfound/${itemId}/image`,
        formData,
        { headers: { "Content-Type": "multipart/form-data" } },
      );
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["lostfound"] });
    },
  });
}

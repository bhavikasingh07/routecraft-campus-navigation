import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import type { Resource } from "@/types";

export function useBookmarks() {
  return useQuery({
    queryKey: ["bookmarks"],
    queryFn: async () => {
      const { data } = await apiClient.get<Resource[]>("/api/resources/bookmarks/me");
      return data;
    },
  });
}

export function useToggleBookmark() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: async ({
      resourceId,
      bookmarked,
    }: {
      resourceId: number;
      bookmarked: boolean;
    }) => {
      if (bookmarked) {
        await apiClient.delete(`/api/resources/${resourceId}/bookmark`);
      } else {
        await apiClient.post(`/api/resources/${resourceId}/bookmark`);
      }
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["bookmarks"] });
    },
  });
}

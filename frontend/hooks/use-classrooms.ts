import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { apiClient } from "@/lib/api-client";
import type { Classroom } from "@/types";

interface ClassroomFilters {
  building_id?: number;
  min_capacity?: number;
}

export function useClassrooms(filters: ClassroomFilters = {}) {
  return useQuery({
    queryKey: ["classrooms", filters],
    queryFn: async () => {
      const { data } = await apiClient.get<Classroom[]>("/api/classrooms", { params: filters });
      return data;
    },
  });
}

interface ClassroomCreateInput {
  building_id: number;
  room_number: string;
  floor?: number;
  capacity: number;
  equipment?: string[];
}

export function useCreateClassroom() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: async (input: ClassroomCreateInput) => {
      const { data } = await apiClient.post<Classroom>("/api/classrooms", input);
      return data;
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ["classrooms"] });
    },
  });
}

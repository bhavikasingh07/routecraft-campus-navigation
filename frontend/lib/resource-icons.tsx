import {
  Briefcase,
  FlaskConical,
  BookOpen,
  Utensils,
  Stethoscope,
  Dumbbell,
  MapPinned,
  type LucideIcon,
} from "lucide-react";
import type { ResourceCategory } from "@/types";

export const RESOURCE_CATEGORY_STYLES: Record<
  ResourceCategory,
  { color: string; icon: LucideIcon; label: string }
> = {
  faculty_office: { color: "#6366F1", icon: Briefcase, label: "Faculty Office" },
  lab: { color: "#8B5CF6", icon: FlaskConical, label: "Lab" },
  library: { color: "#10B981", icon: BookOpen, label: "Library" },
  cafeteria: { color: "#F59E0B", icon: Utensils, label: "Cafeteria" },
  medical: { color: "#EF4444", icon: Stethoscope, label: "Medical" },
  sports: { color: "#06B6D4", icon: Dumbbell, label: "Sports" },
  other: { color: "#64748B", icon: MapPinned, label: "Other" },
};

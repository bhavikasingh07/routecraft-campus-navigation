import { renderToStaticMarkup } from "react-dom/server";
import L from "leaflet";
import {
  GraduationCap,
  FlaskConical,
  BookOpen,
  Utensils,
  Presentation,
  Building2,
  CircleParking,
  Dumbbell,
  type LucideIcon,
} from "lucide-react";
import type { BuildingCategory } from "@/types";

export const CATEGORY_STYLES: Record<
  BuildingCategory,
  { color: string; icon: LucideIcon; label: string }
> = {
  academic: { color: "#6366F1", icon: GraduationCap, label: "Academic" },
  lab: { color: "#8B5CF6", icon: FlaskConical, label: "Lab" },
  library: { color: "#10B981", icon: BookOpen, label: "Library" },
  cafeteria: { color: "#F59E0B", icon: Utensils, label: "Cafeteria" },
  auditorium: { color: "#EC4899", icon: Presentation, label: "Auditorium" },
  hostel: { color: "#06B6D4", icon: Building2, label: "Hostel" },
  parking: { color: "#64748B", icon: CircleParking, label: "Parking" },
  sports: { color: "#EF4444", icon: Dumbbell, label: "Sports" },
};

export function buildCategoryDivIcon(category: BuildingCategory, active = false): L.DivIcon {
  const { color, icon: Icon } = CATEGORY_STYLES[category];
  const size = active ? 34 : 28;
  const html = renderToStaticMarkup(
    <div
      style={{
        width: size,
        height: size,
        borderRadius: "9999px",
        background: color,
        border: "2px solid white",
        boxShadow: "0 1px 4px rgba(0,0,0,0.35)",
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <Icon color="white" size={size * 0.55} strokeWidth={2.25} />
    </div>,
  );

  return L.divIcon({
    html,
    className: "routecraft-marker",
    iconSize: [size, size],
    iconAnchor: [size / 2, size / 2],
    popupAnchor: [0, -size / 2],
  });
}

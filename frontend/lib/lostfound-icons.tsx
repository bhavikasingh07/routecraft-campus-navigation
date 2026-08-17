import {
  Laptop,
  FileText,
  ShoppingBag,
  Watch,
  KeyRound,
  Shirt,
  HelpCircle,
  type LucideIcon,
} from "lucide-react";

export const LOSTFOUND_CATEGORIES = [
  "electronics",
  "documents",
  "bags",
  "accessories",
  "keys",
  "clothing",
  "other",
] as const;

export type LostFoundCategory = (typeof LOSTFOUND_CATEGORIES)[number];

export const LOSTFOUND_CATEGORY_STYLES: Record<
  LostFoundCategory,
  { color: string; icon: LucideIcon; label: string }
> = {
  electronics: { color: "#6366F1", icon: Laptop, label: "Electronics" },
  documents: { color: "#F59E0B", icon: FileText, label: "Documents" },
  bags: { color: "#8B5CF6", icon: ShoppingBag, label: "Bags" },
  accessories: { color: "#06B6D4", icon: Watch, label: "Accessories" },
  keys: { color: "#EF4444", icon: KeyRound, label: "Keys" },
  clothing: { color: "#10B981", icon: Shirt, label: "Clothing" },
  other: { color: "#64748B", icon: HelpCircle, label: "Other" },
};

export function categoryStyle(category: string) {
  return (
    LOSTFOUND_CATEGORY_STYLES[category as LostFoundCategory] ??
    LOSTFOUND_CATEGORY_STYLES.other
  );
}

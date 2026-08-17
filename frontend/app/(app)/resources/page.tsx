"use client";

import * as React from "react";
import { Search, Bookmark, BookmarkCheck } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useResources } from "@/hooks/use-resources";
import { useBookmarks, useToggleBookmark } from "@/hooks/use-bookmarks";
import { RESOURCE_CATEGORY_STYLES } from "@/lib/resource-icons";
import { cn } from "@/lib/utils";
import { StaggerGrid, StaggerItem } from "@/components/motion/stagger-grid";
import type { ResourceCategory } from "@/types";

const CATEGORIES = Object.keys(RESOURCE_CATEGORY_STYLES) as ResourceCategory[];

export default function ResourcesPage() {
  const [search, setSearch] = React.useState("");
  const [category, setCategory] = React.useState<ResourceCategory | null>(null);

  const { data: resources, isLoading } = useResources({
    search: search || undefined,
    category: category ?? undefined,
  });
  const { data: bookmarks } = useBookmarks();
  const toggleBookmark = useToggleBookmark();
  const bookmarkedIds = new Set(bookmarks?.map((b) => b.id));

  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="font-heading text-xl font-medium text-foreground">
          Resource Directory
        </h1>
        <p className="text-sm text-muted-foreground">
          Faculty offices, labs, libraries, and more — bookmark what you use often.
        </p>
      </div>

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
        <div className="relative sm:w-72">
          <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-muted-foreground" />
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search resources..."
            className="pl-8"
          />
        </div>
        <div className="flex flex-wrap gap-1.5">
          <Badge
            onClick={() => setCategory(null)}
            variant={category === null ? "default" : "outline"}
            className="cursor-pointer rounded-full font-normal"
          >
            All
          </Badge>
          {CATEGORIES.map((cat) => (
            <Badge
              key={cat}
              onClick={() => setCategory(cat === category ? null : cat)}
              variant="outline"
              className="cursor-pointer rounded-full border-transparent font-normal"
              style={{
                background: `${RESOURCE_CATEGORY_STYLES[cat].color}${category === cat ? "33" : "1a"}`,
                color: RESOURCE_CATEGORY_STYLES[cat].color,
                borderColor:
                  category === cat ? RESOURCE_CATEGORY_STYLES[cat].color : "transparent",
              }}
            >
              {RESOURCE_CATEGORY_STYLES[cat].label}
            </Badge>
          ))}
        </div>
      </div>

      <StaggerGrid className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {isLoading &&
          Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-24 w-full rounded-lg" />
          ))}
        {resources?.map((resource) => {
          const style = RESOURCE_CATEGORY_STYLES[resource.category];
          const Icon = style.icon;
          const isBookmarked = bookmarkedIds.has(resource.id);
          return (
            <StaggerItem key={resource.id}>
            <Card className="gap-2 p-4">
              <div className="flex items-start justify-between gap-2">
                <div className="flex items-center gap-2.5">
                  <div
                    className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md"
                    style={{ background: `${style.color}22` }}
                  >
                    <Icon className="h-3.5 w-3.5" style={{ color: style.color }} />
                  </div>
                  <span className="text-sm font-medium">{resource.name}</span>
                </div>
                <button
                  onClick={() =>
                    toggleBookmark.mutate({ resourceId: resource.id, bookmarked: isBookmarked })
                  }
                  className={cn(
                    "shrink-0 text-muted-foreground transition-colors hover:text-primary",
                    isBookmarked && "text-primary",
                  )}
                  aria-label={isBookmarked ? "Remove bookmark" : "Add bookmark"}
                >
                  {isBookmarked ? (
                    <BookmarkCheck className="h-4 w-4" />
                  ) : (
                    <Bookmark className="h-4 w-4" />
                  )}
                </button>
              </div>
              {resource.description && (
                <p className="line-clamp-2 text-xs text-muted-foreground">
                  {resource.description}
                </p>
              )}
              {resource.contact_info && (
                <span className="text-xs text-muted-foreground">{resource.contact_info}</span>
              )}
            </Card>
            </StaggerItem>
          );
        })}
        {resources?.length === 0 && !isLoading && (
          <p className="col-span-full py-8 text-center text-sm text-muted-foreground">
            No resources match your search.
          </p>
        )}
      </StaggerGrid>
    </div>
  );
}

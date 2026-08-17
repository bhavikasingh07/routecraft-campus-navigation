"use client";

import * as React from "react";
import dynamic from "next/dynamic";
import { useSearchParams } from "next/navigation";
import { Search, Route as RouteIcon, ArrowLeftRight, X } from "lucide-react";
import { Input } from "@/components/ui/input";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import { useBuildings } from "@/hooks/use-buildings";
import { useShortestPath } from "@/hooks/use-route";
import { BuildingDetailSheet } from "@/components/map/building-detail-sheet";
import { CATEGORY_STYLES } from "@/lib/map-icons";
import { cn } from "@/lib/utils";
import type { Building, BuildingCategory } from "@/types";

const CampusMap = dynamic(() => import("@/components/map/campus-map"), {
  ssr: false,
  loading: () => <Skeleton className="h-full w-full" />,
});

const CATEGORIES = Object.keys(CATEGORY_STYLES) as BuildingCategory[];

function formatDistance(meters: number) {
  return meters >= 1000 ? `${(meters / 1000).toFixed(2)} km` : `${Math.round(meters)} m`;
}

function RoutePanel({
  buildings,
  fromId,
  toId,
  onFromChange,
  onToChange,
  onClear,
}: {
  buildings: Building[];
  fromId: number | null;
  toId: number | null;
  onFromChange: (id: number) => void;
  onToChange: (id: number) => void;
  onClear: () => void;
}) {
  const { data: route, isLoading, isError } = useShortestPath(fromId, toId);
  const buildingNameById = new Map(buildings.map((b) => [b.id.toString(), b.name]));

  return (
    <div className="absolute left-3 right-3 top-3 z-[1000] flex w-auto max-w-80 flex-col gap-2 rounded-lg border border-border bg-surface p-3 shadow-sm sm:right-auto">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-1.5 text-sm font-medium">
          <RouteIcon className="h-3.5 w-3.5 text-primary" />
          Directions
        </div>
        {(fromId || toId) && (
          <button
            onClick={onClear}
            className="text-muted-foreground hover:text-foreground"
            aria-label="Clear route"
          >
            <X className="h-3.5 w-3.5" />
          </button>
        )}
      </div>

      <div className="flex items-center gap-1.5">
        <Select
          value={fromId?.toString() ?? ""}
          onValueChange={(v) => onFromChange(Number(v))}
        >
          <SelectTrigger className="h-8 flex-1 text-xs">
            <SelectValue placeholder="From...">
              {(value: string | null) => (value ? buildingNameById.get(value) : "From...")}
            </SelectValue>
          </SelectTrigger>
          <SelectContent>
            {buildings.map((b) => (
              <SelectItem key={b.id} value={b.id.toString()}>
                {b.name}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
        <button
          onClick={() => {
            if (fromId && toId) {
              onFromChange(toId);
              onToChange(fromId);
            }
          }}
          className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md text-muted-foreground hover:bg-accent"
          aria-label="Swap"
        >
          <ArrowLeftRight className="h-3.5 w-3.5" />
        </button>
      </div>

      <Select value={toId?.toString() ?? ""} onValueChange={(v) => onToChange(Number(v))}>
        <SelectTrigger className="h-8 text-xs">
          <SelectValue placeholder="To...">
            {(value: string | null) => (value ? buildingNameById.get(value) : "To...")}
          </SelectValue>
        </SelectTrigger>
        <SelectContent>
          {buildings.map((b) => (
            <SelectItem key={b.id} value={b.id.toString()}>
              {b.name}
            </SelectItem>
          ))}
        </SelectContent>
      </Select>

      {isLoading && <Skeleton className="h-6 w-full" />}
      {isError && (
        <p className="text-xs text-destructive">No walkable route found between these.</p>
      )}
      {route && (
        <div className="flex gap-1.5">
          <Badge variant="outline" className="rounded-full font-normal">
            {formatDistance(route.total_distance_meters)}
          </Badge>
          <Badge variant="outline" className="rounded-full font-normal">
            ~{Math.max(1, Math.round(route.estimated_time_minutes))} min walk
          </Badge>
        </div>
      )}
    </div>
  );
}

function MapPageContent() {
  const searchParams = useSearchParams();
  const [search, setSearch] = React.useState("");
  const [category, setCategory] = React.useState<BuildingCategory | null>(null);
  const [selected, setSelected] = React.useState<Building | null>(null);
  const [fromId, setFromId] = React.useState<number | null>(null);
  const [toId, setToId] = React.useState<number | null>(() => {
    const to = searchParams.get("to");
    return to ? Number(to) : null;
  });

  const { data: buildings, isLoading } = useBuildings({
    search: search || undefined,
    category: category ?? undefined,
  });
  const { data: allBuildings } = useBuildings();

  const { data: route } = useShortestPath(fromId, toId);

  return (
    <div className="flex h-[calc(100vh-5rem)] md:h-[calc(100vh-3rem)] flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h1 className="font-heading text-xl font-medium text-foreground">Campus Map</h1>
        <p className="text-sm text-muted-foreground">
          Search a building, filter by category, or get walking directions between two.
        </p>
      </div>

      <div className="flex flex-1 flex-col overflow-hidden rounded-lg border border-border md:flex-row">
        <div className="flex max-h-56 w-full shrink-0 flex-col gap-3 overflow-y-auto border-b border-border bg-surface p-3 md:h-auto md:max-h-none md:w-72 md:border-r md:border-b-0">
          <div className="relative">
            <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-muted-foreground" />
            <Input
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search buildings..."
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
                className="cursor-pointer rounded-full border-transparent font-normal capitalize"
                style={{
                  background: `${CATEGORY_STYLES[cat].color}${category === cat ? "33" : "1a"}`,
                  color: CATEGORY_STYLES[cat].color,
                  borderColor: category === cat ? CATEGORY_STYLES[cat].color : "transparent",
                }}
              >
                {CATEGORY_STYLES[cat].label}
              </Badge>
            ))}
          </div>

          <div className="flex flex-col gap-1">
            {isLoading &&
              Array.from({ length: 5 }).map((_, i) => (
                <Skeleton key={i} className="h-12 w-full rounded-md" />
              ))}
            {buildings?.map((building) => {
              const style = CATEGORY_STYLES[building.category];
              const Icon = style.icon;
              return (
                <button
                  key={building.id}
                  onClick={() => setSelected(building)}
                  className={cn(
                    "flex items-center gap-2.5 rounded-md px-2.5 py-2 text-left text-sm transition-colors hover:bg-accent",
                    selected?.id === building.id && "bg-accent",
                  )}
                >
                  <div
                    className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md"
                    style={{ background: `${style.color}22` }}
                  >
                    <Icon className="h-3.5 w-3.5" style={{ color: style.color }} />
                  </div>
                  <div className="flex min-w-0 flex-col">
                    <span className="truncate font-medium">{building.name}</span>
                    <span className="truncate text-xs capitalize text-muted-foreground">
                      {style.label}
                    </span>
                  </div>
                </button>
              );
            })}
            {buildings?.length === 0 && !isLoading && (
              <p className="px-2.5 py-4 text-center text-sm text-muted-foreground">
                No buildings match your search.
              </p>
            )}
          </div>
        </div>

        <div className="relative flex-1">
          <CampusMap
            buildings={buildings ?? []}
            selectedBuilding={selected}
            onSelectBuilding={setSelected}
            routeCoordinates={route?.path_coordinates}
          />
          <RoutePanel
            buildings={allBuildings ?? []}
            fromId={fromId}
            toId={toId}
            onFromChange={setFromId}
            onToChange={setToId}
            onClear={() => {
              setFromId(null);
              setToId(null);
            }}
          />
        </div>
      </div>

      <BuildingDetailSheet
        building={selected}
        onOpenChange={(open) => !open && setSelected(null)}
      />
    </div>
  );
}

export default function MapPage() {
  return (
    <React.Suspense fallback={<Skeleton className="h-[calc(100vh-5rem)] md:h-[calc(100vh-3rem)] w-full" />}>
      <MapPageContent />
    </React.Suspense>
  );
}

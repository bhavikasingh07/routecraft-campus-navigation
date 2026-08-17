"use client";

import * as React from "react";
import { Clock, MapPin, ChevronLeft, ChevronRight } from "lucide-react";
import {
  Sheet,
  SheetContent,
  SheetHeader,
  SheetTitle,
  SheetDescription,
} from "@/components/ui/sheet";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import { CATEGORY_STYLES } from "@/lib/map-icons";
import { resolveUploadUrl } from "@/lib/api-client";
import type { Building } from "@/types";

interface BuildingDetailSheetProps {
  building: Building | null;
  onOpenChange: (open: boolean) => void;
}

function BuildingImageGallery({ building }: { building: Building }) {
  const [imageIndex, setImageIndex] = React.useState(0);
  const style = CATEGORY_STYLES[building.category];
  const Icon = style.icon;
  const images = building.image_urls;

  return (
    <div className="relative flex h-44 w-full items-center justify-center overflow-hidden">
      {images.length > 0 ? (
        <>
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img
            src={resolveUploadUrl(images[imageIndex]) ?? undefined}
            alt={building.name}
            className="h-full w-full object-cover"
          />
          {images.length > 1 && (
            <>
              <button
                onClick={() => setImageIndex((i) => (i === 0 ? images.length - 1 : i - 1))}
                className="absolute left-2 top-1/2 flex h-7 w-7 -translate-y-1/2 items-center justify-center rounded-full bg-black/40 text-white"
                aria-label="Previous photo"
              >
                <ChevronLeft className="h-4 w-4" />
              </button>
              <button
                onClick={() => setImageIndex((i) => (i === images.length - 1 ? 0 : i + 1))}
                className="absolute right-2 top-1/2 flex h-7 w-7 -translate-y-1/2 items-center justify-center rounded-full bg-black/40 text-white"
                aria-label="Next photo"
              >
                <ChevronRight className="h-4 w-4" />
              </button>
            </>
          )}
        </>
      ) : (
        <div
          className="flex h-full w-full items-center justify-center"
          style={{ background: `${style.color}22` }}
        >
          <Icon className="h-14 w-14" style={{ color: style.color }} strokeWidth={1.5} />
        </div>
      )}
    </div>
  );
}

export function BuildingDetailSheet({ building, onOpenChange }: BuildingDetailSheetProps) {
  if (!building) return null;
  const style = CATEGORY_STYLES[building.category];
  const Icon = style.icon;

  return (
    <Sheet open={Boolean(building)} onOpenChange={onOpenChange}>
      <SheetContent side="right" className="w-full gap-0 overflow-y-auto sm:max-w-md">
        <BuildingImageGallery key={building.id} building={building} />

        <div className="flex flex-col gap-4 p-5">
          <SheetHeader className="gap-1 p-0 text-left">
            <div className="flex items-center gap-2">
              <div
                className="flex h-7 w-7 items-center justify-center rounded-md"
                style={{ background: `${style.color}22` }}
              >
                <Icon className="h-4 w-4" style={{ color: style.color }} />
              </div>
              <Badge
                className="rounded-full text-[11px] capitalize"
                style={{ background: `${style.color}22`, color: style.color }}
              >
                {style.label}
              </Badge>
            </div>
            <SheetTitle className="font-heading text-xl font-medium">
              {building.name}
            </SheetTitle>
            {building.description && (
              <SheetDescription>{building.description}</SheetDescription>
            )}
          </SheetHeader>

          <div className="flex flex-col gap-2 text-sm">
            {building.hours && (
              <div className="flex items-center gap-2 text-muted-foreground">
                <Clock className="h-3.5 w-3.5" />
                {building.hours}
              </div>
            )}
            <div className="flex items-center gap-2 text-muted-foreground">
              <MapPin className="h-3.5 w-3.5" />
              {building.latitude.toFixed(5)}, {building.longitude.toFixed(5)}
            </div>
          </div>

          {building.facilities.length > 0 && (
            <div className="flex flex-col gap-2">
              <span className="text-xs font-medium text-muted-foreground">Facilities</span>
              <div className="flex flex-wrap gap-1.5">
                {building.facilities.map((facility) => (
                  <Badge
                    key={facility}
                    variant="outline"
                    className="rounded-full font-normal"
                  >
                    {facility}
                  </Badge>
                ))}
              </div>
            </div>
          )}

          <a href={`/map?to=${building.id}`} className={buttonVariants({ className: "mt-2" })}>
            Get directions
          </a>
        </div>
      </SheetContent>
    </Sheet>
  );
}

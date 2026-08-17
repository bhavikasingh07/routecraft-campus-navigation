"use client";

import * as React from "react";
import { format } from "date-fns";
import { toast } from "sonner";
import { AxiosError } from "axios";
import { Search, Plus, MapPin, Calendar, Sparkles } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Skeleton } from "@/components/ui/skeleton";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import { useAuth } from "@/contexts/auth-context";
import {
  useLostFoundItems,
  useCreateLostFoundItem,
  useResolveLostFoundItem,
  useUploadLostFoundImage,
  useLostFoundMatches,
} from "@/hooks/use-lostfound";
import { resolveUploadUrl } from "@/lib/api-client";
import { LOSTFOUND_CATEGORIES, categoryStyle } from "@/lib/lostfound-icons";
import { cn } from "@/lib/utils";
import { StaggerGrid, StaggerItem } from "@/components/motion/stagger-grid";
import type { ItemType, LostFoundItem } from "@/types";

function ReportItemDialog() {
  const [open, setOpen] = React.useState(false);
  const [itemType, setItemType] = React.useState<ItemType>("lost");
  const [title, setTitle] = React.useState("");
  const [category, setCategory] = React.useState("other");
  const [description, setDescription] = React.useState("");
  const [location, setLocation] = React.useState("");
  const [eventDate, setEventDate] = React.useState(format(new Date(), "yyyy-MM-dd"));
  const [file, setFile] = React.useState<File | null>(null);
  const createItem = useCreateLostFoundItem();
  const uploadImage = useUploadLostFoundImage();

  async function handleSubmit() {
    if (!title) return;
    try {
      const item = await createItem.mutateAsync({
        item_type: itemType,
        title,
        category,
        description: description || undefined,
        location_description: location || undefined,
        event_date: eventDate,
      });
      if (file) {
        await uploadImage.mutateAsync({ itemId: item.id, file });
      }
      toast.success("Report submitted");
      setOpen(false);
      setTitle("");
      setDescription("");
      setLocation("");
      setFile(null);
    } catch {
      toast.error("Could not submit report");
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger render={<Button size="sm"><Plus className="h-3.5 w-3.5" /> Report Item</Button>} />
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Report a lost or found item</DialogTitle>
        </DialogHeader>
        <div className="flex max-h-[70vh] flex-col gap-3 overflow-y-auto pr-1">
          <div className="flex gap-1.5">
            <Badge
              onClick={() => setItemType("lost")}
              variant={itemType === "lost" ? "default" : "outline"}
              className="cursor-pointer rounded-full font-normal"
            >
              I lost something
            </Badge>
            <Badge
              onClick={() => setItemType("found")}
              variant={itemType === "found" ? "default" : "outline"}
              className="cursor-pointer rounded-full font-normal"
            >
              I found something
            </Badge>
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="lf-title">Title</Label>
            <Input id="lf-title" value={title} onChange={(e) => setTitle(e.target.value)} />
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="lf-category">Category</Label>
            <Select value={category} onValueChange={(v) => setCategory(v ?? "other")}>
              <SelectTrigger id="lf-category">
                <SelectValue>{(value: string | null) => categoryStyle(value ?? "other").label}</SelectValue>
              </SelectTrigger>
              <SelectContent>
                {LOSTFOUND_CATEGORIES.map((cat) => (
                  <SelectItem key={cat} value={cat}>
                    {categoryStyle(cat).label}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="lf-description">Description</Label>
            <Textarea
              id="lf-description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={2}
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="lf-location">Location</Label>
              <Input
                id="lf-location"
                value={location}
                onChange={(e) => setLocation(e.target.value)}
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="lf-date">Date</Label>
              <Input
                id="lf-date"
                type="date"
                value={eventDate}
                onChange={(e) => setEventDate(e.target.value)}
              />
            </div>
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="lf-photo">Photo (optional)</Label>
            <Input
              id="lf-photo"
              type="file"
              accept="image/png,image/jpeg,image/webp"
              onChange={(e) => setFile(e.target.files?.[0] ?? null)}
            />
          </div>
          <Button
            onClick={handleSubmit}
            disabled={createItem.isPending || uploadImage.isPending}
            className="mt-1"
          >
            {createItem.isPending || uploadImage.isPending ? "Submitting..." : "Submit report"}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}

function MatchSuggestions({ itemId }: { itemId: number }) {
  const { data: matches, isLoading } = useLostFoundMatches(itemId);
  if (isLoading) return <Skeleton className="h-10 w-full" />;
  if (!matches || matches.length === 0) {
    return <p className="text-xs text-muted-foreground">No potential matches yet.</p>;
  }
  return (
    <div className="flex flex-col gap-1.5">
      {matches.map((m) => (
        <div key={m.id} className="rounded-md border border-border px-2.5 py-1.5 text-xs">
          <span className="font-medium">{m.title}</span>
          <span className="text-muted-foreground"> · {format(new Date(m.event_date), "MMM d")}</span>
        </div>
      ))}
    </div>
  );
}

function ItemCard({ item, currentUserId }: { item: LostFoundItem; currentUserId?: number }) {
  const style = categoryStyle(item.category);
  const Icon = style.icon;
  const [showMatches, setShowMatches] = React.useState(false);
  const resolveItem = useResolveLostFoundItem();
  const canResolve = item.status === "open";

  async function handleResolve() {
    try {
      await resolveItem.mutateAsync(item.id);
      toast.success("Marked as resolved");
    } catch (err) {
      const message =
        err instanceof AxiosError
          ? (err.response?.data?.detail ?? "Could not update item")
          : "Could not update item";
      toast.error(message);
    }
  }

  return (
    <Card className="gap-3 overflow-hidden p-0">
      <div className="relative flex h-32 items-center justify-center overflow-hidden">
        {item.image_url ? (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={resolveUploadUrl(item.image_url) ?? undefined}
            alt={item.title}
            className="h-full w-full object-cover"
          />
        ) : (
          <div
            className="flex h-full w-full items-center justify-center"
            style={{ background: `${style.color}1a` }}
          >
            <Icon className="h-10 w-10" style={{ color: style.color }} strokeWidth={1.5} />
          </div>
        )}
        <Badge
          className="absolute left-2 top-2 rounded-full font-normal capitalize"
          style={{ background: `${style.color}dd`, color: "white" }}
        >
          {item.item_type}
        </Badge>
      </div>

      <div className="flex flex-col gap-2 px-4 pb-4">
        <div className="flex items-center justify-between gap-2">
          <span className="truncate text-sm font-medium">{item.title}</span>
          <Badge
            className={cn(
              "shrink-0 rounded-full font-normal",
              item.status === "open"
                ? "bg-warning-tint text-warning"
                : "bg-success-tint text-success",
            )}
          >
            {item.status === "open" ? "Unresolved" : "Resolved"}
          </Badge>
        </div>

        <div className="flex flex-col gap-1 text-xs text-muted-foreground">
          {item.location_description && (
            <span className="flex items-center gap-1">
              <MapPin className="h-3 w-3" /> {item.location_description}
            </span>
          )}
          <span className="flex items-center gap-1">
            <Calendar className="h-3 w-3" /> {format(new Date(item.event_date), "MMM d, yyyy")}
          </span>
        </div>

        {item.description && (
          <p className="line-clamp-2 text-xs text-muted-foreground">{item.description}</p>
        )}

        <div className="flex items-center gap-2 pt-1">
          {canResolve && item.reporter_id === currentUserId && (
            <Button
              size="sm"
              variant="outline"
              onClick={handleResolve}
              disabled={resolveItem.isPending}
            >
              Mark resolved
            </Button>
          )}
          {canResolve && (
            <Button
              size="sm"
              variant="ghost"
              onClick={() => setShowMatches((v) => !v)}
              className="gap-1 text-muted-foreground"
            >
              <Sparkles className="h-3 w-3" /> Matches
            </Button>
          )}
        </div>
        {showMatches && <MatchSuggestions itemId={item.id} />}
      </div>
    </Card>
  );
}

export default function LostFoundPage() {
  const { user } = useAuth();
  const [typeFilter, setTypeFilter] = React.useState<ItemType | "all">("all");
  const [category, setCategory] = React.useState<string>("all");
  const [search, setSearch] = React.useState("");

  const { data: items, isLoading } = useLostFoundItems({
    item_type: typeFilter === "all" ? undefined : typeFilter,
    category: category === "all" ? undefined : category,
    search: search || undefined,
  });

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="font-heading text-xl font-medium text-foreground">Lost & Found</h1>
          <p className="text-sm text-muted-foreground">
            Report a lost item or something you found around campus.
          </p>
        </div>
        <ReportItemDialog />
      </div>

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
        <div className="relative sm:w-64">
          <Search className="pointer-events-none absolute left-2.5 top-1/2 h-3.5 w-3.5 -translate-y-1/2 text-muted-foreground" />
          <Input
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search items..."
            className="pl-8"
          />
        </div>
        <div className="flex gap-1.5">
          <Badge
            onClick={() => setTypeFilter("all")}
            variant={typeFilter === "all" ? "default" : "outline"}
            className="cursor-pointer rounded-full font-normal"
          >
            All
          </Badge>
          <Badge
            onClick={() => setTypeFilter("lost")}
            variant={typeFilter === "lost" ? "default" : "outline"}
            className="cursor-pointer rounded-full font-normal"
          >
            Lost
          </Badge>
          <Badge
            onClick={() => setTypeFilter("found")}
            variant={typeFilter === "found" ? "default" : "outline"}
            className="cursor-pointer rounded-full font-normal"
          >
            Found
          </Badge>
        </div>
        <Select value={category} onValueChange={(v) => setCategory(v ?? "all")}>
          <SelectTrigger className="sm:w-44">
            <SelectValue>
              {(value: string | null) =>
                !value || value === "all" ? "All categories" : categoryStyle(value).label
              }
            </SelectValue>
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="all">All categories</SelectItem>
            {LOSTFOUND_CATEGORIES.map((cat) => (
              <SelectItem key={cat} value={cat}>
                {categoryStyle(cat).label}
              </SelectItem>
            ))}
          </SelectContent>
        </Select>
      </div>

      <StaggerGrid className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {isLoading &&
          Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-56 w-full rounded-lg" />
          ))}
        {items?.map((item) => (
          <StaggerItem key={item.id}>
            <ItemCard item={item} currentUserId={user?.id} />
          </StaggerItem>
        ))}
        {items?.length === 0 && !isLoading && (
          <p className="col-span-full py-8 text-center text-sm text-muted-foreground">
            No items match your search.
          </p>
        )}
      </StaggerGrid>
    </div>
  );
}

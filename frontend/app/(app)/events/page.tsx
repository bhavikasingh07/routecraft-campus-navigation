"use client";

import * as React from "react";
import { format } from "date-fns";
import { toast } from "sonner";
import { AxiosError } from "axios";
import { PartyPopper, MapPin, User as UserIcon, Heart, Plus } from "lucide-react";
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
import { useEvents } from "@/hooks/use-events";
import { useBuildings } from "@/hooks/use-buildings";
import { apiClient } from "@/lib/api-client";
import { useQueryClient } from "@tanstack/react-query";
import {
  useMyEventRegistrations,
  useMyEventFavorites,
  useToggleRegistration,
  useToggleEventFavorite,
} from "@/hooks/use-event-actions";
import { cn } from "@/lib/utils";
import { StaggerGrid, StaggerItem } from "@/components/motion/stagger-grid";
import type { EventItem } from "@/types";

function CreateEventDialog() {
  const [open, setOpen] = React.useState(false);
  const [title, setTitle] = React.useState("");
  const [description, setDescription] = React.useState("");
  const [startLocal, setStartLocal] = React.useState("");
  const [endLocal, setEndLocal] = React.useState("");
  const [buildingId, setBuildingId] = React.useState<string>("");
  const [department, setDepartment] = React.useState("");
  const [capacity, setCapacity] = React.useState("");
  const [isSubmitting, setIsSubmitting] = React.useState(false);
  const { data: buildings } = useBuildings();
  const queryClient = useQueryClient();

  async function handleCreate() {
    if (!title || !startLocal || !endLocal) return;
    setIsSubmitting(true);
    try {
      await apiClient.post("/api/events", {
        title,
        description: description || undefined,
        start_time: new Date(startLocal).toISOString(),
        end_time: new Date(endLocal).toISOString(),
        building_id: buildingId ? Number(buildingId) : undefined,
        department: department || undefined,
        capacity: capacity ? Number(capacity) : undefined,
      });
      toast.success("Event created");
      queryClient.invalidateQueries({ queryKey: ["events"] });
      setOpen(false);
      setTitle("");
      setDescription("");
      setStartLocal("");
      setEndLocal("");
      setCapacity("");
    } catch (err) {
      const message =
        err instanceof AxiosError
          ? (err.response?.data?.detail ?? "Could not create event")
          : "Could not create event";
      toast.error(message);
    } finally {
      setIsSubmitting(false);
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger render={<Button size="sm"><Plus className="h-3.5 w-3.5" /> New Event</Button>} />
      <DialogContent className="sm:max-w-md">
        <DialogHeader>
          <DialogTitle>Create an event</DialogTitle>
        </DialogHeader>
        <div className="flex max-h-[70vh] flex-col gap-3 overflow-y-auto pr-1">
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="ev-title">Title</Label>
            <Input id="ev-title" value={title} onChange={(e) => setTitle(e.target.value)} />
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="ev-description">Description</Label>
            <Textarea
              id="ev-description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={2}
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="ev-start">Start</Label>
              <Input
                id="ev-start"
                type="datetime-local"
                value={startLocal}
                onChange={(e) => setStartLocal(e.target.value)}
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="ev-end">End</Label>
              <Input
                id="ev-end"
                type="datetime-local"
                value={endLocal}
                onChange={(e) => setEndLocal(e.target.value)}
              />
            </div>
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="ev-venue">Venue</Label>
            <Select value={buildingId} onValueChange={(v) => setBuildingId(v ?? "")}>
              <SelectTrigger id="ev-venue">
                <SelectValue placeholder="Select a building">
                  {(value: string | null) =>
                    value
                      ? (buildings?.find((b) => b.id.toString() === value)?.name ??
                        "Select a building")
                      : "Select a building"
                  }
                </SelectValue>
              </SelectTrigger>
              <SelectContent>
                {buildings?.map((b) => (
                  <SelectItem key={b.id} value={b.id.toString()}>
                    {b.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="ev-department">Department</Label>
              <Input
                id="ev-department"
                value={department}
                onChange={(e) => setDepartment(e.target.value)}
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <Label htmlFor="ev-capacity">Capacity</Label>
              <Input
                id="ev-capacity"
                type="number"
                value={capacity}
                onChange={(e) => setCapacity(e.target.value)}
                placeholder="Unlimited"
              />
            </div>
          </div>
          <Button onClick={handleCreate} disabled={isSubmitting} className="mt-1">
            {isSubmitting ? "Creating..." : "Create event"}
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}

function EventCard({
  event,
  buildingName,
  isRegistered,
  isFavorited,
}: {
  event: EventItem;
  buildingName: string | null;
  isRegistered: boolean;
  isFavorited: boolean;
}) {
  const toggleRegistration = useToggleRegistration();
  const toggleFavorite = useToggleEventFavorite();
  const isFull = event.capacity !== null && event.registered_count >= event.capacity;

  async function handleRegisterClick() {
    try {
      await toggleRegistration.mutateAsync({ eventId: event.id, registered: isRegistered });
      toast.success(isRegistered ? "Registration cancelled" : "You're registered!");
    } catch (err) {
      const message =
        err instanceof AxiosError
          ? (err.response?.data?.detail ?? "Could not update registration")
          : "Could not update registration";
      toast.error(message);
    }
  }

  return (
    <Card className="gap-3 p-4">
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-2.5">
          <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-success-tint text-success">
            <PartyPopper className="h-4 w-4" />
          </div>
          <div className="flex flex-col">
            <span className="text-sm font-medium">{event.title}</span>
            <span className="text-xs text-muted-foreground">
              {format(new Date(event.start_time), "EEE, MMM d · h:mm a")}
            </span>
          </div>
        </div>
        <button
          onClick={() =>
            toggleFavorite.mutate({ eventId: event.id, favorited: isFavorited })
          }
          className={cn(
            "shrink-0 text-muted-foreground transition-colors hover:text-destructive",
            isFavorited && "text-destructive",
          )}
          aria-label={isFavorited ? "Remove favorite" : "Add favorite"}
        >
          <Heart className={cn("h-4 w-4", isFavorited && "fill-current")} />
        </button>
      </div>

      {event.description && (
        <p className="line-clamp-2 text-xs text-muted-foreground">{event.description}</p>
      )}

      <div className="flex flex-wrap items-center gap-3 text-xs text-muted-foreground">
        {(buildingName || event.venue_name) && (
          <span className="flex items-center gap-1">
            <MapPin className="h-3 w-3" /> {buildingName ?? event.venue_name}
          </span>
        )}
        <span className="flex items-center gap-1">
          <UserIcon className="h-3 w-3" /> {event.organizer_name}
        </span>
      </div>

      <div className="flex items-center justify-between">
        <Badge
          className={cn(
            "rounded-full font-normal",
            isFull && !isRegistered
              ? "bg-destructive-tint text-destructive"
              : "bg-primary-tint text-primary",
          )}
        >
          {event.registered_count}
          {event.capacity !== null ? ` / ${event.capacity}` : ""} registered
        </Badge>
        <Button
          size="sm"
          variant={isRegistered ? "outline" : "default"}
          onClick={handleRegisterClick}
          disabled={toggleRegistration.isPending || (isFull && !isRegistered)}
        >
          {isRegistered ? "Cancel" : isFull ? "Full" : "Register"}
        </Button>
      </div>
    </Card>
  );
}

export default function EventsPage() {
  const { user } = useAuth();
  const [upcomingOnly, setUpcomingOnly] = React.useState(true);
  const { data: events, isLoading } = useEvents({ upcoming_only: upcomingOnly });
  const { data: buildings } = useBuildings();
  const { data: registrations } = useMyEventRegistrations();
  const { data: favorites } = useMyEventFavorites();

  const buildingNameById = new Map(buildings?.map((b) => [b.id, b.name]));

  return (
    <div className="flex flex-col gap-4">
      <div className="flex items-start justify-between gap-4">
        <div>
          <h1 className="font-heading text-xl font-medium text-foreground">Events</h1>
          <p className="text-sm text-muted-foreground">
            Register, save favorites, and see live capacity.
          </p>
        </div>
        {(user?.role === "admin" || user?.role === "faculty") && <CreateEventDialog />}
      </div>

      <div className="flex gap-1.5">
        <Badge
          onClick={() => setUpcomingOnly(true)}
          variant={upcomingOnly ? "default" : "outline"}
          className="cursor-pointer rounded-full font-normal"
        >
          Upcoming
        </Badge>
        <Badge
          onClick={() => setUpcomingOnly(false)}
          variant={!upcomingOnly ? "default" : "outline"}
          className="cursor-pointer rounded-full font-normal"
        >
          All events
        </Badge>
      </div>

      <StaggerGrid className="grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
        {isLoading &&
          Array.from({ length: 6 }).map((_, i) => (
            <Skeleton key={i} className="h-36 w-full rounded-lg" />
          ))}
        {events?.map((event) => (
          <StaggerItem key={event.id}>
            <EventCard
              event={event}
              buildingName={
                event.building_id ? (buildingNameById.get(event.building_id) ?? null) : null
              }
              isRegistered={registrations?.has(event.id) ?? false}
              isFavorited={favorites?.has(event.id) ?? false}
            />
          </StaggerItem>
        ))}
        {events?.length === 0 && !isLoading && (
          <p className="col-span-full py-8 text-center text-sm text-muted-foreground">
            No events to show.
          </p>
        )}
      </StaggerGrid>
    </div>
  );
}

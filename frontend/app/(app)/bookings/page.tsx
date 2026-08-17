"use client";

import * as React from "react";
import { format } from "date-fns";
import { toast } from "sonner";
import { AxiosError } from "axios";
import { Users, DoorOpen, Plus } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Textarea } from "@/components/ui/textarea";
import { Skeleton } from "@/components/ui/skeleton";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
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
import { useBuildings } from "@/hooks/use-buildings";
import { useClassrooms, useCreateClassroom } from "@/hooks/use-classrooms";
import {
  useClassroomSchedule,
  useCreateBooking,
  useMyBookings,
  useCancelBooking,
} from "@/hooks/use-bookings";
import { cn } from "@/lib/utils";
import type { Classroom } from "@/types";

function statusTint(status: string) {
  if (status === "confirmed") return "bg-success-tint text-success";
  return "bg-muted text-muted-foreground";
}

function ClassroomCard({
  classroom,
  buildingName,
  selected,
  onSelect,
}: {
  classroom: Classroom;
  buildingName: string;
  selected: boolean;
  onSelect: () => void;
}) {
  return (
    <button
      onClick={onSelect}
      className={cn(
        "flex flex-col gap-1.5 rounded-lg border border-border bg-surface p-3 text-left transition-colors hover:border-primary/40",
        selected && "border-primary bg-primary-tint/40",
      )}
    >
      <div className="flex items-center gap-2">
        <div className="flex h-7 w-7 items-center justify-center rounded-md bg-primary-tint text-primary">
          <DoorOpen className="h-3.5 w-3.5" />
        </div>
        <div className="flex flex-col">
          <span className="text-sm font-medium">{classroom.room_number}</span>
          <span className="text-xs text-muted-foreground">{buildingName}</span>
        </div>
      </div>
      <div className="flex items-center gap-3 text-xs text-muted-foreground">
        <span className="flex items-center gap-1">
          <Users className="h-3 w-3" /> {classroom.capacity}
        </span>
        {classroom.equipment.slice(0, 2).map((eq) => (
          <Badge key={eq} variant="outline" className="rounded-full font-normal">
            {eq}
          </Badge>
        ))}
      </div>
    </button>
  );
}

function AddClassroomDialog({ buildingId }: { buildingId: number | null }) {
  const [open, setOpen] = React.useState(false);
  const [roomNumber, setRoomNumber] = React.useState("");
  const [capacity, setCapacity] = React.useState("30");
  const createClassroom = useCreateClassroom();

  async function handleCreate() {
    if (!buildingId || !roomNumber) return;
    try {
      await createClassroom.mutateAsync({
        building_id: buildingId,
        room_number: roomNumber,
        capacity: Number(capacity),
      });
      toast.success("Classroom added");
      setOpen(false);
      setRoomNumber("");
    } catch {
      toast.error("Could not add classroom");
    }
  }

  return (
    <Dialog open={open} onOpenChange={setOpen}>
      <DialogTrigger
        render={
          <Button variant="outline" size="sm" disabled={!buildingId}>
            <Plus className="h-3.5 w-3.5" /> Add Classroom
          </Button>
        }
      />
      <DialogContent>
        <DialogHeader>
          <DialogTitle>Add a classroom</DialogTitle>
        </DialogHeader>
        <div className="flex flex-col gap-3">
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="clsrm-room-number">Room number</Label>
            <Input
              id="clsrm-room-number"
              value={roomNumber}
              onChange={(e) => setRoomNumber(e.target.value)}
            />
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="clsrm-capacity">Capacity</Label>
            <Input
              id="clsrm-capacity"
              type="number"
              value={capacity}
              onChange={(e) => setCapacity(e.target.value)}
            />
          </div>
          <Button onClick={handleCreate} disabled={createClassroom.isPending}>
            Create
          </Button>
        </div>
      </DialogContent>
    </Dialog>
  );
}

function BookRoomTab() {
  const { user } = useAuth();
  const [buildingId, setBuildingId] = React.useState<number | null>(null);
  const [selectedClassroom, setSelectedClassroom] = React.useState<Classroom | null>(null);
  const [minCapacity, setMinCapacity] = React.useState("");
  const [startLocal, setStartLocal] = React.useState("");
  const [endLocal, setEndLocal] = React.useState("");
  const [purpose, setPurpose] = React.useState("");

  const { data: buildings } = useBuildings();
  const { data: classrooms, isLoading: loadingClassrooms } = useClassrooms({
    building_id: buildingId ?? undefined,
    min_capacity: minCapacity ? Number(minCapacity) : undefined,
  });
  const { data: schedule } = useClassroomSchedule(selectedClassroom?.id ?? null);
  const createBooking = useCreateBooking();

  const buildingNameById = new Map(buildings?.map((b) => [b.id, b.name]));

  async function handleBook() {
    if (!selectedClassroom || !startLocal || !endLocal) return;
    try {
      await createBooking.mutateAsync({
        classroom_id: selectedClassroom.id,
        start_time: new Date(startLocal).toISOString(),
        end_time: new Date(endLocal).toISOString(),
        purpose: purpose || undefined,
      });
      toast.success("Room booked");
      setStartLocal("");
      setEndLocal("");
      setPurpose("");
    } catch (err) {
      const message =
        err instanceof AxiosError
          ? (err.response?.data?.detail ?? "Could not book this room")
          : "Could not book this room";
      toast.error(message);
    }
  }

  return (
    <div className="grid grid-cols-1 gap-4 lg:grid-cols-[320px_1fr]">
      <div className="flex flex-col gap-3">
        <div className="flex items-center gap-2">
          <Select
            value={buildingId?.toString() ?? "all"}
            onValueChange={(v) => setBuildingId(v === "all" ? null : Number(v))}
          >
            <SelectTrigger className="flex-1">
              <SelectValue placeholder="All buildings">
                {(value: string | null) =>
                  !value || value === "all"
                    ? "All buildings"
                    : (buildings?.find((b) => b.id.toString() === value)?.name ?? "All buildings")
                }
              </SelectValue>
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="all">All buildings</SelectItem>
              {buildings?.map((b) => (
                <SelectItem key={b.id} value={b.id.toString()}>
                  {b.name}
                </SelectItem>
              ))}
            </SelectContent>
          </Select>
          <Input
            type="number"
            placeholder="Min cap."
            className="w-24"
            value={minCapacity}
            onChange={(e) => setMinCapacity(e.target.value)}
          />
        </div>

        {user?.role === "admin" && <AddClassroomDialog buildingId={buildingId} />}

        <div className="flex flex-col gap-2">
          {loadingClassrooms &&
            Array.from({ length: 4 }).map((_, i) => (
              <Skeleton key={i} className="h-16 w-full rounded-lg" />
            ))}
          {classrooms?.map((classroom) => (
            <ClassroomCard
              key={classroom.id}
              classroom={classroom}
              buildingName={buildingNameById.get(classroom.building_id) ?? ""}
              selected={selectedClassroom?.id === classroom.id}
              onSelect={() => setSelectedClassroom(classroom)}
            />
          ))}
          {classrooms?.length === 0 && !loadingClassrooms && (
            <p className="py-6 text-center text-sm text-muted-foreground">
              No classrooms match these filters.
            </p>
          )}
        </div>
      </div>

      <div>
        {!selectedClassroom ? (
          <div className="flex h-full min-h-64 items-center justify-center rounded-lg border border-dashed border-border text-sm text-muted-foreground">
            Select a room to view its schedule and book it.
          </div>
        ) : (
          <Card className="gap-4 p-5">
            <div className="flex items-center justify-between">
              <div>
                <h2 className="font-heading text-lg font-medium">
                  {selectedClassroom.room_number}
                </h2>
                <span className="text-xs text-muted-foreground">
                  {buildingNameById.get(selectedClassroom.building_id)} · Capacity{" "}
                  {selectedClassroom.capacity}
                </span>
              </div>
            </div>

            <div className="flex flex-col gap-2">
              <span className="text-xs font-medium text-muted-foreground">
                Upcoming bookings
              </span>
              {schedule?.length === 0 && (
                <p className="text-sm text-muted-foreground">No bookings yet — wide open.</p>
              )}
              {schedule?.map((booking) => (
                <div
                  key={booking.id}
                  className="flex items-center justify-between rounded-md border border-border px-3 py-2 text-sm"
                >
                  <span>
                    {format(new Date(booking.start_time), "MMM d, h:mm a")} &ndash;{" "}
                    {format(new Date(booking.end_time), "h:mm a")}
                  </span>
                  <Badge className={cn("rounded-full font-normal", statusTint(booking.status))}>
                    {booking.status}
                  </Badge>
                </div>
              ))}
            </div>

            <div className="flex flex-col gap-3 border-t border-border pt-4">
              <span className="text-xs font-medium text-muted-foreground">Book this room</span>
              <div className="grid grid-cols-2 gap-3">
                <div className="flex flex-col gap-1.5">
                  <Label htmlFor="bk-start">Start</Label>
                  <Input
                    id="bk-start"
                    type="datetime-local"
                    value={startLocal}
                    onChange={(e) => setStartLocal(e.target.value)}
                  />
                </div>
                <div className="flex flex-col gap-1.5">
                  <Label htmlFor="bk-end">End</Label>
                  <Input
                    id="bk-end"
                    type="datetime-local"
                    value={endLocal}
                    onChange={(e) => setEndLocal(e.target.value)}
                  />
                </div>
              </div>
              <div className="flex flex-col gap-1.5">
                <Label htmlFor="bk-purpose">Purpose (optional)</Label>
                <Textarea
                  id="bk-purpose"
                  value={purpose}
                  onChange={(e) => setPurpose(e.target.value)}
                  placeholder="Study group, club meeting, ..."
                  rows={2}
                />
              </div>
              <Button
                onClick={handleBook}
                disabled={createBooking.isPending || !startLocal || !endLocal}
                className="w-fit"
              >
                {createBooking.isPending ? "Booking..." : "Confirm booking"}
              </Button>
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}

function MyBookingsTab() {
  const { data: bookings, isLoading } = useMyBookings();
  const cancelBooking = useCancelBooking();

  return (
    <div className="flex flex-col gap-2">
      {isLoading &&
        Array.from({ length: 3 }).map((_, i) => (
          <Skeleton key={i} className="h-16 w-full rounded-lg" />
        ))}
      {bookings?.map((booking) => (
        <Card key={booking.id} className="flex-row items-center justify-between p-4">
          <div className="flex flex-col gap-0.5">
            <span className="text-sm font-medium">
              {format(new Date(booking.start_time), "EEE, MMM d · h:mm a")} &ndash;{" "}
              {format(new Date(booking.end_time), "h:mm a")}
            </span>
            {booking.purpose && (
              <span className="text-xs text-muted-foreground">{booking.purpose}</span>
            )}
          </div>
          <div className="flex items-center gap-2">
            <Badge className={cn("rounded-full font-normal", statusTint(booking.status))}>
              {booking.status}
            </Badge>
            {booking.status === "confirmed" && (
              <Button
                variant="outline"
                size="sm"
                onClick={() => cancelBooking.mutate(booking.id)}
                disabled={cancelBooking.isPending}
              >
                Cancel
              </Button>
            )}
          </div>
        </Card>
      ))}
      {bookings?.length === 0 && !isLoading && (
        <p className="py-8 text-center text-sm text-muted-foreground">
          You haven&apos;t booked any rooms yet.
        </p>
      )}
    </div>
  );
}

export default function BookingsPage() {
  return (
    <div className="flex flex-col gap-4">
      <div>
        <h1 className="font-heading text-xl font-medium text-foreground">Classroom Booking</h1>
        <p className="text-sm text-muted-foreground">
          Find a room, check its schedule, and reserve a time slot.
        </p>
      </div>

      <Tabs defaultValue="book">
        <TabsList>
          <TabsTrigger value="book">Book a Room</TabsTrigger>
          <TabsTrigger value="mine">My Bookings</TabsTrigger>
        </TabsList>
        <TabsContent value="book" className="pt-4">
          <BookRoomTab />
        </TabsContent>
        <TabsContent value="mine" className="pt-4">
          <MyBookingsTab />
        </TabsContent>
      </Tabs>
    </div>
  );
}

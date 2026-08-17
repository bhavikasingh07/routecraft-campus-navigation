"use client";

import Link from "next/link";
import { format } from "date-fns";
import { motion } from "framer-motion";
import { Building2, PartyPopper, Compass, Map, CalendarCheck, PackageSearch } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Skeleton } from "@/components/ui/skeleton";
import { useAuth } from "@/contexts/auth-context";
import { useBuildings } from "@/hooks/use-buildings";
import { useEvents } from "@/hooks/use-events";
import { useResources } from "@/hooks/use-resources";

function greeting() {
  const hour = new Date().getHours();
  if (hour < 12) return "Good morning";
  if (hour < 17) return "Good afternoon";
  return "Good evening";
}

const staggerContainer = {
  hidden: {},
  show: { transition: { staggerChildren: 0.06 } },
};

const staggerItem = {
  hidden: { opacity: 0, y: 8 },
  show: { opacity: 1, y: 0, transition: { duration: 0.25, ease: "easeOut" as const } },
};

const SHORTCUTS = [
  { href: "/map", label: "Campus Map", icon: Map, tint: "bg-primary-tint text-primary" },
  { href: "/bookings", label: "Book a Room", icon: CalendarCheck, tint: "bg-success-tint text-success" },
  { href: "/events", label: "Events", icon: PartyPopper, tint: "bg-warning-tint text-warning" },
  { href: "/lost-found", label: "Lost & Found", icon: PackageSearch, tint: "bg-destructive-tint text-destructive" },
];

export default function DashboardPage() {
  const { user } = useAuth();
  const { data: buildings, isLoading: loadingBuildings } = useBuildings();
  const { data: events, isLoading: loadingEvents } = useEvents({ upcoming_only: true });
  const { data: resources, isLoading: loadingResources } = useResources();

  const stats = [
    {
      label: "Buildings on campus",
      value: buildings?.length,
      icon: Building2,
      tint: "bg-primary-tint text-primary",
      loading: loadingBuildings,
    },
    {
      label: "Upcoming events",
      value: events?.length,
      icon: PartyPopper,
      tint: "bg-success-tint text-success",
      loading: loadingEvents,
    },
    {
      label: "Campus resources",
      value: resources?.length,
      icon: Compass,
      tint: "bg-warning-tint text-warning",
      loading: loadingResources,
    },
  ];

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-start justify-between gap-4">
        <div className="flex flex-col gap-1">
          <h1 className="font-heading text-xl font-medium text-foreground">
            {greeting()}, {user?.full_name.split(" ")[0]}
          </h1>
          <p className="text-sm text-muted-foreground">
            {format(new Date(), "EEEE, MMMM d")}
          </p>
        </div>
      </div>

      <motion.div
        variants={staggerContainer}
        initial="hidden"
        animate="show"
        className="grid grid-cols-1 gap-3 sm:grid-cols-3"
      >
        {stats.map(({ label, value, icon: Icon, tint, loading }) => (
          <motion.div key={label} variants={staggerItem}>
            <Card className="flex-row items-center gap-3 p-4">
              <div
                className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-md ${tint}`}
              >
                <Icon className="h-4 w-4" />
              </div>
              <div className="flex flex-col">
                <span className="text-[11px] text-muted-foreground">{label}</span>
                {loading ? (
                  <Skeleton className="mt-1 h-5 w-8" />
                ) : (
                  <span className="text-[19px] font-medium leading-tight">{value ?? 0}</span>
                )}
              </div>
            </Card>
          </motion.div>
        ))}
      </motion.div>

      <motion.div
        variants={staggerContainer}
        initial="hidden"
        animate="show"
        className="grid grid-cols-2 gap-3 sm:grid-cols-4"
      >
        {SHORTCUTS.map(({ href, label, icon: Icon, tint }) => (
          <motion.div key={href} variants={staggerItem} whileHover={{ y: -2 }}>
            <Link href={href}>
              <Card className="items-center gap-2 p-4 text-center transition-colors hover:bg-accent">
                <div className={`flex h-9 w-9 items-center justify-center rounded-md ${tint}`}>
                  <Icon className="h-4.5 w-4.5" />
                </div>
                <span className="text-xs font-medium">{label}</span>
              </Card>
            </Link>
          </motion.div>
        ))}
      </motion.div>

      <div className="flex flex-col gap-3">
        <h2 className="text-sm font-medium text-foreground">Upcoming events</h2>
        <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
          {loadingEvents &&
            Array.from({ length: 2 }).map((_, i) => (
              <Skeleton key={i} className="h-20 w-full rounded-lg" />
            ))}
          {events?.slice(0, 4).map((event) => (
            <Card key={event.id} className="gap-2 p-4">
              <div className="flex items-center gap-2">
                <div className="flex h-6.5 w-6.5 shrink-0 items-center justify-center rounded-md bg-success-tint text-success">
                  <PartyPopper className="h-3.5 w-3.5" />
                </div>
                <span className="truncate text-sm font-medium">{event.title}</span>
              </div>
              <span className="text-xs text-muted-foreground">
                {format(new Date(event.start_time), "MMM d, h:mm a")}
              </span>
              <div>
                <Badge className="rounded-full bg-primary-tint text-primary hover:bg-primary-tint">
                  {event.registered_count}
                  {event.capacity ? ` / ${event.capacity}` : ""} registered
                </Badge>
              </div>
            </Card>
          ))}
          {events?.length === 0 && !loadingEvents && (
            <p className="text-sm text-muted-foreground">No upcoming events right now.</p>
          )}
        </div>
      </div>
    </div>
  );
}

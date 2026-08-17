"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { format } from "date-fns";
import {
  AreaChart,
  Area,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from "recharts";
import {
  Users,
  Activity,
  CalendarCheck,
  PartyPopper,
  PackageSearch,
  PackageCheck,
  CheckCircle2,
  DoorOpen,
} from "lucide-react";
import { Card } from "@/components/ui/card";
import { Skeleton } from "@/components/ui/skeleton";
import { useAuth } from "@/contexts/auth-context";
import { useAnalyticsSummary } from "@/hooks/use-analytics";
import { StaggerGrid, StaggerItem } from "@/components/motion/stagger-grid";

function StatCard({
  label,
  value,
  icon: Icon,
  tint,
}: {
  label: string;
  value: React.ReactNode;
  icon: React.ComponentType<{ className?: string }>;
  tint: string;
}) {
  return (
    <Card className="flex-row items-center gap-3 p-4">
      <div className={`flex h-8 w-8 shrink-0 items-center justify-center rounded-md ${tint}`}>
        <Icon className="h-4 w-4" />
      </div>
      <div className="flex flex-col">
        <span className="text-[11px] text-muted-foreground">{label}</span>
        <span className="text-[19px] font-medium leading-tight">{value}</span>
      </div>
    </Card>
  );
}

function ChartCard({ title, children }: { title: string; children: React.ReactNode }) {
  return (
    <Card className="gap-3 p-4">
      <h3 className="text-sm font-medium">{title}</h3>
      <div className="h-56 w-full">{children}</div>
    </Card>
  );
}

const tooltipStyle = {
  background: "var(--surface)",
  border: "1px solid var(--border)",
  borderRadius: "8px",
  fontSize: "12px",
};

export default function AdminAnalyticsPage() {
  const { user, isLoading: authLoading } = useAuth();
  const router = useRouter();
  const { data, isLoading } = useAnalyticsSummary();

  React.useEffect(() => {
    if (!authLoading && user && user.role !== "admin") {
      router.replace("/dashboard");
    }
  }, [authLoading, user, router]);

  if (isLoading || !data) {
    return (
      <div className="flex flex-col gap-4">
        <Skeleton className="h-8 w-64" />
        <div className="grid grid-cols-2 gap-3 sm:grid-cols-4">
          {Array.from({ length: 8 }).map((_, i) => (
            <Skeleton key={i} className="h-20 w-full rounded-lg" />
          ))}
        </div>
        <Skeleton className="h-64 w-full rounded-lg" />
      </div>
    );
  }

  const trendData = data.bookings_over_time.map((b, i) => ({
    date: format(new Date(b.date), "MMM d"),
    bookings: b.count,
    registrations: data.event_registrations_over_time[i]?.count ?? 0,
  }));

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="font-heading text-xl font-medium text-foreground">Analytics</h1>
        <p className="text-sm text-muted-foreground">
          Campus-wide activity at a glance — admin only.
        </p>
      </div>

      <StaggerGrid className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        <StaggerItem>
          <StatCard
            label="Total users"
            value={data.total_users}
            icon={Users}
            tint="bg-primary-tint text-primary"
          />
        </StaggerItem>
        <StaggerItem>
          <StatCard
            label="Active (7d)"
            value={data.active_users_7d}
            icon={Activity}
            tint="bg-success-tint text-success"
          />
        </StaggerItem>
        <StaggerItem>
          <StatCard
            label="Active (30d)"
            value={data.active_users_30d}
            icon={Activity}
            tint="bg-success-tint text-success"
          />
        </StaggerItem>
        <StaggerItem>
          <StatCard
            label="Total bookings"
            value={data.total_bookings}
            icon={CalendarCheck}
            tint="bg-warning-tint text-warning"
          />
        </StaggerItem>
        <StaggerItem>
          <StatCard
            label="Event registrations"
            value={data.total_event_registrations}
            icon={PartyPopper}
            tint="bg-warning-tint text-warning"
          />
        </StaggerItem>
        <StaggerItem>
          <StatCard
            label="Lost items"
            value={data.lost_items_count}
            icon={PackageSearch}
            tint="bg-destructive-tint text-destructive"
          />
        </StaggerItem>
        <StaggerItem>
          <StatCard
            label="Found items"
            value={data.found_items_count}
            icon={PackageCheck}
            tint="bg-primary-tint text-primary"
          />
        </StaggerItem>
        <StaggerItem>
          <StatCard
            label="Resolution rate"
            value={`${data.resolution_rate}%`}
            icon={CheckCircle2}
            tint="bg-success-tint text-success"
          />
        </StaggerItem>
      </StaggerGrid>

      <div className="grid grid-cols-1 gap-4 lg:grid-cols-2">
        <ChartCard title="Bookings & registrations, last 15 days">
          <ResponsiveContainer width="100%" height="100%">
            <AreaChart data={trendData} margin={{ left: -20, right: 8, top: 8 }}>
              <defs>
                <linearGradient id="bookingsFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="var(--primary)" stopOpacity={0.35} />
                  <stop offset="100%" stopColor="var(--primary)" stopOpacity={0} />
                </linearGradient>
                <linearGradient id="registrationsFill" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%" stopColor="var(--success)" stopOpacity={0.35} />
                  <stop offset="100%" stopColor="var(--success)" stopOpacity={0} />
                </linearGradient>
              </defs>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
              <XAxis
                dataKey="date"
                tick={{ fontSize: 11, fill: "var(--muted-foreground)" }}
                interval={2}
                tickLine={false}
                axisLine={{ stroke: "var(--border)" }}
              />
              <YAxis
                tick={{ fontSize: 11, fill: "var(--muted-foreground)" }}
                tickLine={false}
                axisLine={false}
                allowDecimals={false}
              />
              <Tooltip contentStyle={tooltipStyle} />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <Area
                type="monotone"
                dataKey="bookings"
                name="Bookings"
                stroke="var(--primary)"
                fill="url(#bookingsFill)"
                strokeWidth={2}
              />
              <Area
                type="monotone"
                dataKey="registrations"
                name="Event registrations"
                stroke="var(--success)"
                fill="url(#registrationsFill)"
                strokeWidth={2}
              />
            </AreaChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Lost & found by category">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={data.lost_found_by_category} margin={{ left: -20, right: 8, top: 8 }}>
              <CartesianGrid strokeDasharray="3 3" stroke="var(--border)" vertical={false} />
              <XAxis
                dataKey="category"
                tick={{ fontSize: 11, fill: "var(--muted-foreground)" }}
                tickLine={false}
                axisLine={{ stroke: "var(--border)" }}
              />
              <YAxis
                tick={{ fontSize: 11, fill: "var(--muted-foreground)" }}
                tickLine={false}
                axisLine={false}
                allowDecimals={false}
              />
              <Tooltip contentStyle={tooltipStyle} />
              <Legend wrapperStyle={{ fontSize: 12 }} />
              <Bar dataKey="lost_count" name="Lost" fill="var(--destructive)" radius={[4, 4, 0, 0]} />
              <Bar dataKey="found_count" name="Found" fill="var(--success)" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>
      </div>

      <div className="flex flex-col gap-3">
        <h2 className="text-sm font-medium text-foreground">Busiest classrooms</h2>
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
          {data.busiest_classrooms.map((room) => (
            <Card key={room.room_number} className="flex-row items-center gap-3 p-3">
              <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-md bg-primary-tint text-primary">
                <DoorOpen className="h-4 w-4" />
              </div>
              <div className="flex flex-col">
                <span className="text-sm font-medium">{room.room_number}</span>
                <span className="text-xs text-muted-foreground">
                  {room.building_name} · {room.booking_count} bookings
                </span>
              </div>
            </Card>
          ))}
          {data.busiest_classrooms.length === 0 && (
            <p className="text-sm text-muted-foreground">No bookings yet.</p>
          )}
        </div>
      </div>
    </div>
  );
}

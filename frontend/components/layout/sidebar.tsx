"use client";

import * as React from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import {
  LayoutDashboard,
  Map,
  CalendarCheck,
  PartyPopper,
  PackageSearch,
  Compass,
  Bot,
  BarChart3,
  LogOut,
  Menu,
} from "lucide-react";
import { useAuth } from "@/contexts/auth-context";
import { cn } from "@/lib/utils";
import { resolveUploadUrl } from "@/lib/api-client";
import { Sheet, SheetContent, SheetTitle } from "@/components/ui/sheet";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/map", label: "Campus Map", icon: Map },
  { href: "/bookings", label: "Bookings", icon: CalendarCheck },
  { href: "/events", label: "Events", icon: PartyPopper },
  { href: "/lost-found", label: "Lost & Found", icon: PackageSearch },
  { href: "/resources", label: "Resources", icon: Compass },
  { href: "/assistant", label: "Assistant", icon: Bot },
];

function SidebarContent({ onNavigate }: { onNavigate?: () => void }) {
  const pathname = usePathname();
  const { user, logout } = useAuth();

  const initials =
    user?.full_name
      .split(" ")
      .map((part) => part[0])
      .slice(0, 2)
      .join("")
      .toUpperCase() ?? "";

  return (
    <div className="flex h-full flex-col">
      <div className="flex items-center gap-2 px-4 pt-5 pb-6">
        <div className="flex h-7 w-7 items-center justify-center rounded-md bg-primary font-heading text-sm text-primary-foreground">
          R
        </div>
        <span className="font-heading text-sm font-medium text-sidebar-foreground">
          RouteCraft
        </span>
      </div>

      <div className="flex flex-1 flex-col gap-1 px-3">
        <span className="mb-1 px-2 text-[10px] font-medium uppercase tracking-wide text-muted-foreground">
          Menu
        </span>
        {NAV_ITEMS.map(({ href, label, icon: Icon }) => {
          const active = pathname === href || pathname.startsWith(`${href}/`);
          return (
            <Link
              key={href}
              href={href}
              onClick={onNavigate}
              className={cn(
                "flex items-center gap-2.5 rounded-md px-2.5 py-2 text-sm transition-colors",
                active
                  ? "bg-sidebar-accent text-sidebar-accent-foreground font-medium"
                  : "text-sidebar-foreground/70 hover:bg-sidebar-accent/60 hover:text-sidebar-foreground",
              )}
            >
              <Icon className="h-4 w-4 shrink-0" />
              {label}
            </Link>
          );
        })}

        {user?.role === "admin" && (
          <Link
            href="/admin"
            onClick={onNavigate}
            className={cn(
              "flex items-center gap-2.5 rounded-md px-2.5 py-2 text-sm transition-colors",
              pathname.startsWith("/admin")
                ? "bg-sidebar-accent text-sidebar-accent-foreground font-medium"
                : "text-sidebar-foreground/70 hover:bg-sidebar-accent/60 hover:text-sidebar-foreground",
            )}
          >
            <BarChart3 className="h-4 w-4 shrink-0" />
            Analytics
          </Link>
        )}
      </div>

      <div className="flex items-center gap-2.5 border-t border-sidebar-border px-4 py-3">
        <Link
          href="/profile"
          onClick={onNavigate}
          className="flex min-w-0 flex-1 items-center gap-2.5"
        >
          <div className="flex h-7 w-7 shrink-0 items-center justify-center overflow-hidden rounded-full bg-primary-tint text-[11px] font-medium text-primary">
            {user?.profile_image_url ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img
                src={resolveUploadUrl(user.profile_image_url) ?? undefined}
                alt={user.full_name}
                className="h-full w-full object-cover"
              />
            ) : (
              initials
            )}
          </div>
          <div className="flex min-w-0 flex-col">
            <span className="truncate text-xs font-medium text-sidebar-foreground">
              {user?.full_name}
            </span>
            <span className="truncate text-[11px] capitalize text-muted-foreground">
              {user?.role}
            </span>
          </div>
        </Link>
        <button
          onClick={() => logout()}
          className="flex h-7 w-7 shrink-0 items-center justify-center rounded-md text-muted-foreground transition-colors hover:bg-sidebar-accent hover:text-sidebar-accent-foreground"
          aria-label="Log out"
        >
          <LogOut className="h-4 w-4" />
        </button>
      </div>
    </div>
  );
}

export function Sidebar() {
  return (
    <aside className="hidden h-screen w-[200px] shrink-0 flex-col border-r border-sidebar-border bg-sidebar md:flex">
      <SidebarContent />
    </aside>
  );
}

export function MobileHeader() {
  const [open, setOpen] = React.useState(false);

  return (
    <header className="flex h-12 shrink-0 items-center gap-2 border-b border-border bg-surface px-3 md:hidden">
      <button
        onClick={() => setOpen(true)}
        className="flex h-8 w-8 items-center justify-center rounded-md text-foreground hover:bg-accent"
        aria-label="Open menu"
      >
        <Menu className="h-4.5 w-4.5" />
      </button>
      <div className="flex items-center gap-2">
        <div className="flex h-6 w-6 items-center justify-center rounded-md bg-primary font-heading text-xs text-primary-foreground">
          R
        </div>
        <span className="font-heading text-sm font-medium">RouteCraft</span>
      </div>

      <Sheet open={open} onOpenChange={setOpen}>
        <SheetContent side="left" className="w-[240px] gap-0 bg-sidebar p-0">
          <SheetTitle className="sr-only">Navigation</SheetTitle>
          <SidebarContent onNavigate={() => setOpen(false)} />
        </SheetContent>
      </Sheet>
    </header>
  );
}

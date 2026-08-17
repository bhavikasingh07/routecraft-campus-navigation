"use client";

import * as React from "react";
import { useForm } from "react-hook-form";
import { toast } from "sonner";
import { Camera } from "lucide-react";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { useAuth } from "@/contexts/auth-context";
import { apiClient, resolveUploadUrl } from "@/lib/api-client";

interface ProfileFormValues {
  full_name: string;
  department: string;
}

export default function ProfilePage() {
  const { user, refreshUser } = useAuth();
  const fileInputRef = React.useRef<HTMLInputElement>(null);
  const [isUploading, setIsUploading] = React.useState(false);
  const { register, handleSubmit, formState } = useForm<ProfileFormValues>({
    values: {
      full_name: user?.full_name ?? "",
      department: user?.department ?? "",
    },
  });

  async function onSubmit(values: ProfileFormValues) {
    try {
      await apiClient.patch("/api/users/me", values);
      await refreshUser();
      toast.success("Profile updated");
    } catch {
      toast.error("Could not update profile");
    }
  }

  async function onAvatarSelected(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0];
    if (!file) return;
    setIsUploading(true);
    try {
      const formData = new FormData();
      formData.append("file", file);
      await apiClient.post("/api/users/me/avatar", formData, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      await refreshUser();
      toast.success("Profile photo updated");
    } catch {
      toast.error("Could not upload photo");
    } finally {
      setIsUploading(false);
      e.target.value = "";
    }
  }

  if (!user) return null;
  const initials = user.full_name
    .split(" ")
    .map((p) => p[0])
    .slice(0, 2)
    .join("")
    .toUpperCase();

  return (
    <div className="flex flex-col gap-6">
      <div>
        <h1 className="font-heading text-xl font-medium text-foreground">Your profile</h1>
        <p className="text-sm text-muted-foreground">Manage your account details.</p>
      </div>

      <Card className="max-w-lg gap-6 p-6">
        <div className="flex items-center gap-4">
          <button
            onClick={() => fileInputRef.current?.click()}
            disabled={isUploading}
            className="group relative flex h-16 w-16 shrink-0 items-center justify-center overflow-hidden rounded-full bg-primary-tint text-lg font-medium text-primary"
          >
            {user.profile_image_url ? (
              // eslint-disable-next-line @next/next/no-img-element
              <img
                src={resolveUploadUrl(user.profile_image_url) ?? undefined}
                alt={user.full_name}
                className="h-full w-full object-cover"
              />
            ) : (
              initials
            )}
            <div className="absolute inset-0 flex items-center justify-center bg-black/40 opacity-0 transition-opacity group-hover:opacity-100">
              <Camera className="h-5 w-5 text-white" />
            </div>
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept="image/png,image/jpeg,image/webp"
            className="hidden"
            onChange={onAvatarSelected}
          />
          <div className="flex flex-col gap-1">
            <span className="text-sm font-medium">{user.email}</span>
            <Badge className="w-fit rounded-full bg-primary-tint text-primary capitalize hover:bg-primary-tint">
              {user.role}
            </Badge>
          </div>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="flex flex-col gap-4">
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="full_name">Full name</Label>
            <Input id="full_name" {...register("full_name")} />
          </div>
          <div className="flex flex-col gap-1.5">
            <Label htmlFor="department">Department</Label>
            <Input id="department" {...register("department")} />
          </div>
          <Button type="submit" disabled={formState.isSubmitting} className="mt-1 w-fit">
            Save changes
          </Button>
        </form>
      </Card>
    </div>
  );
}

"use client";

import * as React from "react";
import { useRouter } from "next/navigation";
import { apiClient, tokenStorage } from "@/lib/api-client";
import type { User, UserRole } from "@/types";

interface RegisterInput {
  email: string;
  password: string;
  full_name: string;
  role?: UserRole;
  department?: string;
}

interface AuthContextValue {
  user: User | null;
  isLoading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (input: RegisterInput) => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<User>;
}

const AuthContext = React.createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = React.useState<User | null>(null);
  const [isLoading, setIsLoading] = React.useState(true);
  const router = useRouter();

  const fetchMe = React.useCallback(async () => {
    const { data } = await apiClient.get<User>("/api/auth/me");
    setUser(data);
    return data;
  }, []);

  React.useEffect(() => {
    let cancelled = false;
    async function bootstrap() {
      if (!tokenStorage.getAccessToken()) {
        setIsLoading(false);
        return;
      }
      try {
        const me = await fetchMe();
        if (!cancelled) setUser(me);
      } catch {
        tokenStorage.clear();
      } finally {
        if (!cancelled) setIsLoading(false);
      }
    }
    bootstrap();
    return () => {
      cancelled = true;
    };
  }, [fetchMe]);

  const login = React.useCallback(
    async (email: string, password: string) => {
      const { data } = await apiClient.post("/api/auth/login", { email, password });
      tokenStorage.setTokens(data.access_token, data.refresh_token);
      await fetchMe();
      router.push("/dashboard");
    },
    [fetchMe, router],
  );

  const register = React.useCallback(
    async (input: RegisterInput) => {
      const { data } = await apiClient.post("/api/auth/register", input);
      tokenStorage.setTokens(data.access_token, data.refresh_token);
      await fetchMe();
      router.push("/dashboard");
    },
    [fetchMe, router],
  );

  const logout = React.useCallback(async () => {
    const refreshToken = tokenStorage.getRefreshToken();
    try {
      if (refreshToken) {
        await apiClient.post("/api/auth/logout", { refresh_token: refreshToken });
      }
    } catch {
      // best-effort revocation; clear local state regardless
    }
    tokenStorage.clear();
    setUser(null);
    router.push("/login");
  }, [router]);

  const value = React.useMemo(
    () => ({ user, isLoading, login, register, logout, refreshUser: fetchMe }),
    [user, isLoading, login, register, logout, fetchMe],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = React.useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}

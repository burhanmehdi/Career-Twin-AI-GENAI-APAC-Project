"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import { api, tokenStore } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Input } from "@/components/ui/input";

export function AuthForm({ mode }: { mode: "login" | "register" }) {
  const router = useRouter();
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(formData: FormData) {
    setError("");
    setLoading(true);
    try {
      const email = String(formData.get("email"));
      const password = String(formData.get("password"));
      const result = mode === "register"
        ? await api.register({ email, password, full_name: String(formData.get("full_name")) })
        : await api.login({ email, password });
      tokenStore.set(result.access_token);
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Something went wrong");
    } finally {
      setLoading(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center px-5">
      <Card className="w-full max-w-md">
        <h1 className="text-2xl font-semibold">{mode === "register" ? "Create your Career Twin" : "Welcome back"}</h1>
        <form action={submit} className="mt-6 grid gap-4">
          {mode === "register" && <Input name="full_name" placeholder="Full name" required minLength={2} />}
          <Input name="email" type="email" placeholder="Email" required />
          <Input name="password" type="password" placeholder="Password" required minLength={8} />
          {error && <p className="rounded-md border border-red-400/40 bg-red-500/10 p-3 text-sm text-red-500">{error}</p>}
          <Button disabled={loading}>{loading ? "Working..." : mode === "register" ? "Create account" : "Login"}</Button>
        </form>
        <p className="mt-5 text-sm text-foreground/70">
          {mode === "register" ? "Already have an account?" : "Need an account?"}{" "}
          <Link className="font-medium text-primary" href={mode === "register" ? "/login" : "/register"}>
            {mode === "register" ? "Login" : "Register"}
          </Link>
        </p>
      </Card>
    </main>
  );
}

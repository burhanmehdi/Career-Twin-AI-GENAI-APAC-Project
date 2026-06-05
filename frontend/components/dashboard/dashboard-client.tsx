"use client";

import { useEffect, useMemo, useState } from "react";
import { useRouter } from "next/navigation";
import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { BarChart3, FileUp, LogOut, Moon, RefreshCw, Sparkles, Sun } from "lucide-react";
import { useTheme } from "next-themes";
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from "recharts";
import { api, tokenStore } from "@/lib/api";
import { Button } from "@/components/ui/button";
import { Card } from "@/components/ui/card";
import { Progress } from "@/components/ui/progress";

const targetRoles = ["AI Engineer", "Machine Learning Engineer", "Data Scientist", "GenAI Engineer", "Backend Developer", "Full Stack Developer", "Product Manager"];
const metrics = [
  { label: "Technical", key: "technical_score", color: "181 72% 30%" },
  { label: "Projects", key: "project_score", color: "231 57% 58%" },
  { label: "Experience", key: "experience_score", color: "151 62% 36%" },
  { label: "Communication", key: "communication_score", color: "37 92% 50%" }
];

export function DashboardClient() {
  const router = useRouter();
  const queryClient = useQueryClient();
  const { theme, setTheme } = useTheme();
  const [targetRole, setTargetRole] = useState("AI Engineer");
  const [message, setMessage] = useState("");

  useEffect(() => {
    if (!tokenStore.get()) router.replace("/login");
  }, [router]);

  const dashboard = useQuery({ queryKey: ["dashboard"], queryFn: api.dashboard, retry: false });
  const refresh = () => queryClient.invalidateQueries({ queryKey: ["dashboard"] });

  const upload = useMutation({
    mutationFn: async (file: File) => {
      await api.uploadResume(file);
      return api.generateCareer();
    },
    onSuccess: () => {
      setMessage("Resume uploaded and Career Twin generated.");
      refresh();
    },
    onError: (err) => setMessage(err instanceof Error ? err.message : "Upload failed")
  });
  const gap = useMutation({
    mutationFn: () => api.skillGap(targetRole),
    onSuccess: () => {
      setMessage("Skill gap updated.");
      refresh();
    },
    onError: (err) => setMessage(err instanceof Error ? err.message : "Action failed")
  });
  const roadmap = useMutation({
    mutationFn: () => api.roadmap(targetRole),
    onSuccess: () => {
      setMessage("Roadmap generated.");
      refresh();
    },
    onError: (err) => setMessage(err instanceof Error ? err.message : "Action failed")
  });
  const review = useMutation({
    mutationFn: api.review,
    onSuccess: () => {
      setMessage("Resume review generated.");
      refresh();
    },
    onError: (err) => setMessage(err instanceof Error ? err.message : "Action failed")
  });

  const data = dashboard.data;
  const score = Number(data?.score?.overall_score ?? 0);
  const chartData = useMemo(() => data?.role_matches ?? [], [data?.role_matches]);

  function logout() {
    tokenStore.clear();
    router.push("/");
  }

  return (
    <main className="min-h-screen">
      <header className="glass-header sticky top-0 z-10 border-b backdrop-blur-xl">
        <div className="mx-auto flex max-w-7xl items-center justify-between px-5 py-4">
          <div>
            <p className="text-sm font-medium text-primary">Career Twin AI</p>
            <h1 className="text-xl font-semibold tracking-normal">Dashboard</h1>
          </div>
          <div className="flex gap-2">
            <Button variant="ghost" onClick={() => setTheme(theme === "dark" ? "light" : "dark")} title="Toggle theme">
              {theme === "dark" ? <Sun size={18} /> : <Moon size={18} />}
            </Button>
            <Button variant="secondary" onClick={logout}><LogOut size={16} /> Logout</Button>
          </div>
        </div>
      </header>

      <div className="mx-auto grid max-w-7xl items-start gap-5 px-5 py-6 lg:grid-cols-[1.2fr_.8fr]">
        <section className="grid content-start gap-5">
          <Card className="brand-card">
            <div className="flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
              <div>
                <p className="text-xs font-semibold uppercase tracking-[0.14em] text-primary">Profile source</p>
                <h2 className="mt-1 text-lg font-semibold">Resume Upload</h2>
                <p className="mt-1 max-w-xl text-sm leading-6 text-foreground/68">Upload a PDF or DOCX to refresh your twin, score, and role matches.</p>
              </div>
              <label className="inline-flex h-10 cursor-pointer items-center justify-center gap-2 rounded-md bg-primary px-4 text-sm font-medium text-white shadow-sm transition hover:brightness-95">
                <FileUp size={16} /> Upload resume
                <input className="sr-only" type="file" accept=".pdf,.docx" onChange={(event) => event.target.files?.[0] && upload.mutate(event.target.files[0])} />
              </label>
            </div>
            {(upload.isPending || dashboard.isLoading) && <p className="mt-4 text-sm text-foreground/65">Analyzing career signals...</p>}
            {message && <p className="mt-4 rounded-md border bg-card/80 p-3 text-sm shadow-sm">{message}</p>}
          </Card>

          <div className="grid items-start gap-5 md:grid-cols-4">
            {metrics.map((metric) => {
              const value = Number(data?.score?.[metric.key] ?? 0);
              return (
              <Card key={metric.key} className="metric-card min-h-0" style={{ "--metric-color": metric.color } as React.CSSProperties}>
                <div className="flex items-center justify-between">
                  <p className="text-sm text-foreground/60">{metric.label}</p>
                  <span className="metric-chip rounded-sm px-2 py-1 text-xs font-semibold">Score</span>
                </div>
                <p className="mt-2 text-2xl font-semibold">{Number(value ?? 0)}</p>
                <Progress value={Number(value ?? 0)} />
              </Card>
              );
            })}
          </div>

          <Card className="min-h-[360px]">
            <div className="mb-5 flex items-center justify-between">
              <h2 className="text-lg font-semibold">Role Match</h2>
              <div className="rounded-md bg-primary/12 p-2 text-primary">
                <BarChart3 size={20} />
              </div>
            </div>
            {chartData.length ? (
              <ResponsiveContainer width="100%" height={280}>
                <BarChart data={chartData}>
                  <CartesianGrid strokeDasharray="3 3" stroke="hsl(var(--border))" />
                  <XAxis dataKey="role" tick={{ fontSize: 11 }} interval={0} angle={-18} textAnchor="end" height={72} />
                  <YAxis domain={[0, 100]} />
                  <Tooltip cursor={{ fill: "hsl(var(--muted) / 0.45)" }} contentStyle={{ background: "hsl(var(--card))", border: "1px solid hsl(var(--border))", borderRadius: 8 }} />
                  <Bar dataKey="match" fill="hsl(var(--accent))" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <EmptyState text="Upload a resume to see match percentages." />
            )}
          </Card>
        </section>

        <aside className="grid content-start gap-5">
          <Card className="brand-card">
            <p className="text-sm font-medium text-foreground/64">Overall Career Score</p>
            <div className="mt-3 flex items-end gap-2">
              <span className="text-5xl font-semibold">{score}</span>
              <span className="pb-2 text-foreground/60">/100</span>
            </div>
            <Progress value={score} />
          </Card>

          <Card>
            <h2 className="text-lg font-semibold">Career Actions</h2>
            <select className="mt-4 h-10 w-full rounded-md border bg-card px-3 text-sm outline-none transition focus:border-primary focus:ring-2 focus:ring-primary/20" value={targetRole} onChange={(event) => setTargetRole(event.target.value)}>
              {targetRoles.map((role) => <option key={role}>{role}</option>)}
            </select>
            <div className="mt-4 grid gap-2">
              <Button variant="secondary" onClick={() => gap.mutate()} disabled={gap.isPending}><Sparkles size={16} /> Skill gap</Button>
              <Button variant="secondary" onClick={() => roadmap.mutate()} disabled={roadmap.isPending}><RefreshCw size={16} /> Roadmap</Button>
              <Button variant="secondary" onClick={() => review.mutate()} disabled={review.isPending}><FileUp size={16} /> Resume review</Button>
            </div>
          </Card>

          <Card>
            <h2 className="text-lg font-semibold">Skill Gap</h2>
            {data?.latest_skill_gap ? (
              <div className="mt-4 grid gap-3 text-sm">
                <Pills title="Existing" items={data.latest_skill_gap.existing_skills} />
                <Pills title="Priority Missing" items={data.latest_skill_gap.priority_skills} tone="accent" />
              </div>
            ) : <EmptyState text="Generate a skill gap for your target role." />}
          </Card>

          <Card>
            <h2 className="text-lg font-semibold">Roadmap Preview</h2>
            {data?.latest_roadmap ? (
              <div className="mt-4 grid gap-3">
                <RoadmapBlock title="30 Days" items={data.latest_roadmap["30_day_plan"]} />
                <RoadmapBlock title="60 Days" items={data.latest_roadmap["60_day_plan"]} />
                <RoadmapBlock title="90 Days" items={data.latest_roadmap["90_day_plan"]} />
              </div>
            ) : <EmptyState text="Generate a roadmap for your selected target role." />}
          </Card>

          <Card>
            <h2 className="text-lg font-semibold">Resume Insights</h2>
            {data?.latest_resume_review ? (
              <div className="mt-4 text-sm">
                <p className="font-medium">ATS Score: {data.latest_resume_review.ats_score}/100</p>
                <ul className="mt-3 grid gap-2 text-foreground/70">
                  {data.latest_resume_review.recommendations.slice(0, 3).map((item) => <li key={item}>{item}</li>)}
                </ul>
              </div>
            ) : <EmptyState text="Run a resume review to see ATS guidance." />}
          </Card>
        </aside>
      </div>
    </main>
  );
}

function RoadmapBlock({ title, items }: { title: string; items: unknown }) {
  const planItems = Array.isArray(items) ? items.slice(0, 2) as { week: number; focus: string; outcome: string }[] : [];
  return (
    <div className="rounded-md border bg-card/70 p-3">
      <p className="text-sm font-semibold text-primary">{title}</p>
      <div className="mt-2 grid gap-2">
        {planItems.map((item) => (
          <div key={`${title}-${item.week}`} className="text-sm">
            <p className="font-medium">Week {item.week}: {item.focus}</p>
            <p className="mt-1 text-xs leading-5 text-foreground/62">{item.outcome}</p>
          </div>
        ))}
      </div>
    </div>
  );
}

function EmptyState({ text }: { text: string }) {
  return <p className="rounded-md border bg-card/70 p-4 text-sm text-foreground/65">{text}</p>;
}

function Pills({ title, items, tone = "primary" }: { title: string; items: string[]; tone?: "primary" | "accent" }) {
  return (
    <div>
      <p className="mb-2 text-foreground/60">{title}</p>
      <div className="flex flex-wrap gap-2">
        {items.length ? items.map((item) => <span key={item} className={`rounded-sm px-2 py-1 text-xs font-medium ${tone === "primary" ? "bg-[hsl(var(--success)/.14)] text-[hsl(var(--success))]" : "bg-[hsl(var(--warning)/.16)] text-[hsl(var(--warning))]"}`}>{item}</span>) : <span className="text-foreground/55">None</span>}
      </div>
    </div>
  );
}

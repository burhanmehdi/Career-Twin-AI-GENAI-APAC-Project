import Link from "next/link";
import { ArrowRight, BrainCircuit, FileText, Route, ShieldCheck } from "lucide-react";
import { Button } from "@/components/ui/button";

const features = [
  { icon: FileText, title: "Resume Intelligence", text: "Extracts education, skills, projects, experience, and certifications from PDF or DOCX resumes." },
  { icon: BrainCircuit, title: "Career Twin Score", text: "Creates a structured profile and scores technical, project, experience, and communication readiness." },
  { icon: Route, title: "Role Roadmaps", text: "Compares target roles against your current profile and builds 30, 60, and 90 day plans." },
  { icon: ShieldCheck, title: "Mock AI Ready", text: "Runs fully without a Gemini API key using realistic local mock intelligence." }
];

export default function Home() {
  return (
    <main className="min-h-screen">
      <section className="relative overflow-hidden border-b">
        <div className="absolute inset-0 bg-[linear-gradient(120deg,rgba(20,184,166,.18),transparent_38%,rgba(245,158,11,.18))]" />
        <div className="relative mx-auto grid max-w-6xl gap-10 px-5 py-16 md:grid-cols-[1.05fr_.95fr] md:py-24">
          <div className="flex flex-col justify-center">
            <p className="mb-4 text-sm font-semibold text-primary">Career intelligence for students and job seekers</p>
            <h1 className="max-w-3xl text-4xl font-semibold tracking-normal md:text-6xl">Career Twin AI</h1>
            <p className="mt-5 max-w-2xl text-lg leading-8 text-foreground/72">
              Upload a resume, discover your best-fit roles, spot missing skills, improve your resume, and follow a personalized learning roadmap.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link href="/register"><Button>Create twin <ArrowRight size={16} /></Button></Link>
              <Link href="/login"><Button variant="secondary">Login</Button></Link>
            </div>
          </div>
          <div className="rounded-lg border bg-card p-4 shadow-xl">
            <div className="grid gap-3">
              {["Career Score 82/100", "AI Engineer Match 88%", "Missing: RAG, MLOps, LangChain", "ATS Score 76/100"].map((item) => (
                <div key={item} className="rounded-md border bg-background p-4 text-sm font-medium">{item}</div>
              ))}
            </div>
          </div>
        </div>
      </section>
      <section className="mx-auto grid max-w-6xl gap-4 px-5 py-10 md:grid-cols-4">
        {features.map((feature) => (
          <div key={feature.title} className="rounded-lg border bg-card p-5">
            <feature.icon className="mb-4 text-primary" size={24} />
            <h2 className="font-semibold">{feature.title}</h2>
            <p className="mt-2 text-sm leading-6 text-foreground/70">{feature.text}</p>
          </div>
        ))}
      </section>
    </main>
  );
}

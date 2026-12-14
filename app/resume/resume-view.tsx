"use client";

import { useMemo, useState } from "react";
import Link from "next/link";
import { AnimatePresence, motion } from "framer-motion";
import {
  ArrowRight, Award, Briefcase, ChevronDown, ExternalLink, Github,
  GraduationCap, Linkedin, Mail, MapPin, Mic, Sparkles, X,
} from "lucide-react";
import { cn } from "@/lib/utils";
import { FadeUp, PageTransition, StaggerGrid, StaggerItem } from "@/components/ui/animate";
import {
  CERTIFICATIONS, EDUCATION, EXPERIENCE, PROFILE, PROJECTS, SKILLS,
  SKILL_CATEGORIES, SPEAKING, STATS, type ExperienceItem, type SkillCategory,
} from "@/lib/resume-data";

const VISIBLE_HIGHLIGHTS = 3;

/* ── Small building blocks ─────────────────────────────── */
function Eyebrow({ children }: { children: React.ReactNode }) {
  return (
    <p className="text-xs font-bold uppercase tracking-[0.12em] text-primary">{children}</p>
  );
}

function SectionTitle({ eyebrow, title, subtitle }: { eyebrow: string; title: string; subtitle?: string }) {
  return (
    <FadeUp className="mb-10 space-y-3">
      <Eyebrow>{eyebrow}</Eyebrow>
      <h2 className="text-[clamp(1.6rem,4vw,2.5rem)] font-bold tracking-[-0.03em] leading-tight text-foreground">
        {title}
      </h2>
      {subtitle && (
        <p className="text-muted-foreground text-[1.0625rem] max-w-[560px] leading-relaxed">{subtitle}</p>
      )}
    </FadeUp>
  );
}

function SkillChip({
  name, active, dimmed, onClick, count,
}: { name: string; active: boolean; dimmed?: boolean; onClick: () => void; count?: number }) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={active}
      className={cn(
        "inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-[13px] font-medium",
        "border transition-all duration-200 active:scale-95",
        active
          ? "bg-primary text-white border-primary shadow-[0_0_18px_rgba(0,122,255,0.35)]"
          : "glass-subtle border-foreground/10 text-foreground/80 hover:text-foreground hover:border-primary/40",
        dimmed && !active && "opacity-40",
      )}
    >
      {name}
      {count !== undefined && (
        <span className={cn("text-[11px] tabular-nums", active ? "text-white/80" : "text-muted-foreground")}>
          {count}
        </span>
      )}
    </button>
  );
}

/* ── Experience card ───────────────────────────────────── */
function ExperienceCard({
  item, selectedSkill, onSkill,
}: { item: ExperienceItem; selectedSkill: string | null; onSkill: (s: string) => void }) {
  const [open, setOpen] = useState(false);
  const matches = selectedSkill ? item.skills.includes(selectedSkill) : true;
  const shown = open ? item.highlights : item.highlights.slice(0, VISIBLE_HIGHLIGHTS);
  const hidden = item.highlights.length - VISIBLE_HIGHLIGHTS;

  return (
    <div className="relative pl-8 sm:pl-10">
      {/* Timeline dot */}
      <span
        className={cn(
          "absolute left-0 top-7 w-[13px] h-[13px] rounded-full border-2 transition-colors",
          item.current ? "bg-primary border-primary" : "bg-background border-foreground/25",
          selectedSkill && matches && "ring-4 ring-primary/20",
        )}
      />
      <motion.article
        animate={{ opacity: matches ? 1 : 0.38, scale: matches ? 1 : 0.985 }}
        transition={{ duration: 0.25 }}
        className={cn(
          "rounded-[24px] glass border border-foreground/8 p-6 sm:p-7",
          selectedSkill && matches && "border-primary/40 shadow-[0_0_28px_rgba(0,122,255,0.12)]",
        )}
      >
        <div className="flex flex-col sm:flex-row sm:items-start sm:justify-between gap-2">
          <div className="space-y-1">
            <div className="flex items-center gap-2 flex-wrap">
              <h3 className="text-lg font-semibold tracking-[-0.02em] text-foreground">{item.company}</h3>
              <span className="text-xs text-muted-foreground">{item.context}</span>
            </div>
            <p className="text-sm font-medium text-foreground/80">{item.role}</p>
          </div>
          <span
            className={cn(
              "self-start shrink-0 px-3 py-1 rounded-full text-xs font-medium",
              item.current ? "glass-blue text-primary" : "bg-foreground/5 text-muted-foreground",
            )}
          >
            {item.period}
          </span>
        </div>

        <p className="mt-4 text-sm text-muted-foreground leading-relaxed">{item.summary}</p>

        <ul className="mt-4 space-y-2.5">
          <AnimatePresence initial={false}>
            {shown.map((h) => (
              <motion.li
                key={h}
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                exit={{ opacity: 0, height: 0 }}
                transition={{ duration: 0.22 }}
                className="flex gap-3 text-sm leading-relaxed text-foreground/85"
              >
                <span className="mt-[9px] w-1.5 h-1.5 rounded-full bg-primary shrink-0" />
                <span>{h}</span>
              </motion.li>
            ))}
          </AnimatePresence>
        </ul>

        {hidden > 0 && (
          <button
            type="button"
            onClick={() => setOpen((v) => !v)}
            className="mt-3 inline-flex items-center gap-1 text-sm font-medium text-primary hover:underline"
          >
            {open ? "Show less" : `Show ${hidden} more`}
            <ChevronDown className={cn("w-4 h-4 transition-transform", open && "rotate-180")} />
          </button>
        )}

        <div className="mt-5 flex flex-wrap gap-1.5">
          {item.skills.map((s) => (
            <button
              key={s}
              type="button"
              onClick={() => onSkill(s)}
              className={cn(
                "px-2.5 py-1 rounded-full text-[11px] font-medium border transition-colors",
                s === selectedSkill
                  ? "bg-primary text-white border-primary"
                  : "border-foreground/10 text-muted-foreground hover:text-foreground hover:border-primary/40",
              )}
            >
              {s}
            </button>
          ))}
        </div>
      </motion.article>
    </div>
  );
}

/* ── Page ──────────────────────────────────────────────── */
export function ResumeView() {
  const [category, setCategory] = useState<SkillCategory | "All">("All");
  const [selectedSkill, setSelectedSkill] = useState<string | null>(null);

  const usage = useMemo(() => {
    const map = new Map<string, string[]>();
    for (const s of SKILLS) map.set(s.name, []);
    for (const e of EXPERIENCE) for (const s of e.skills) map.get(s)?.push(e.company);
    for (const p of PROJECTS) for (const s of p.skills) map.get(s)?.push(p.title);
    return map;
  }, []);

  const visibleSkills = SKILLS.filter((s) => category === "All" || s.category === category);

  const toggleSkill = (name: string) => {
    setSelectedSkill((cur) => (cur === name ? null : name));
  };

  const pickFromCard = (name: string) => {
    setSelectedSkill((cur) => (cur === name ? null : name));
    const cat = SKILLS.find((s) => s.name === name)?.category;
    if (cat && category !== "All" && category !== cat) setCategory(cat);
  };

  return (
    <PageTransition>
      {/* ── Hero ─────────────────────────────────────────── */}
      <section className="relative pt-24 pb-16 px-6 overflow-hidden">
        <div className="absolute inset-0 pointer-events-none overflow-hidden">
          <div
            className="absolute top-0 left-1/2 -translate-x-1/2 w-[min(760px,100vw)] h-[420px]"
            style={{ background: "radial-gradient(ellipse at center top, rgba(0,122,255,0.08) 0%, transparent 70%)" }}
          />
        </div>

        <div className="relative z-10 max-w-4xl mx-auto text-center space-y-6">
          <FadeUp>
            <span className="inline-flex items-center gap-2 px-4 py-1.5 rounded-full glass-blue text-primary text-xs font-bold uppercase tracking-[0.08em]">
              <span className="w-1.5 h-1.5 rounded-full bg-primary animate-orbital-pulse" />
              Resume
            </span>
          </FadeUp>

          <FadeUp delay={0.06}>
            <h1 className="text-[clamp(2.4rem,6vw,4.2rem)] font-bold tracking-[-0.04em] leading-[1.03] text-foreground">
              {PROFILE.name}
            </h1>
            <p className="mt-3 text-[clamp(1.1rem,2.6vw,1.5rem)] font-semibold tracking-[-0.02em]">
              <span className="text-foreground/80">{PROFILE.role} · </span>
              <span className="text-gradient-blue">{PROFILE.headline}</span>
            </p>
          </FadeUp>

          <FadeUp delay={0.12}>
            <p className="text-[1.0625rem] text-muted-foreground leading-relaxed max-w-[640px] mx-auto">
              {PROFILE.summary}
            </p>
          </FadeUp>

          <FadeUp delay={0.16}>
            <div className="flex items-center justify-center gap-3 flex-wrap">
              <a
                href={`mailto:${PROFILE.email}`}
                className="inline-flex items-center gap-2 px-6 py-3 rounded-full bg-primary text-white text-sm font-semibold transition-all duration-200 hover:shadow-[0_0_24px_rgba(0,122,255,0.40)] hover:-translate-y-px active:scale-95 no-underline"
              >
                <Mail className="w-4 h-4" /> Get in touch
              </a>
              <a
                href={PROFILE.linkedin}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-full glass border border-foreground/10 text-sm font-medium text-foreground transition-all hover:border-primary/40 no-underline"
              >
                <Linkedin className="w-4 h-4" /> LinkedIn
              </a>
              <a
                href={PROFILE.github}
                target="_blank"
                rel="noopener noreferrer"
                className="inline-flex items-center gap-2 px-5 py-3 rounded-full glass border border-foreground/10 text-sm font-medium text-foreground transition-all hover:border-primary/40 no-underline"
              >
                <Github className="w-4 h-4" /> GitHub
              </a>
            </div>
            <p className="mt-4 inline-flex items-center gap-1.5 text-xs text-muted-foreground">
              <MapPin className="w-3.5 h-3.5" /> {PROFILE.location}
            </p>
          </FadeUp>
        </div>

        {/* Stats */}
        <StaggerGrid className="relative z-10 max-w-4xl mx-auto mt-12 grid grid-cols-2 md:grid-cols-4 gap-3 sm:gap-4">
          {STATS.map((s) => (
            <StaggerItem key={s.label}>
              <div className="h-full rounded-[22px] glass border border-foreground/8 px-4 py-5 text-center">
                <p className="text-[clamp(1.6rem,4vw,2.2rem)] font-bold tracking-[-0.04em] text-gradient-blue tabular-nums">
                  {s.value}
                </p>
                <p className="mt-1 text-xs text-muted-foreground leading-snug">{s.label}</p>
              </div>
            </StaggerItem>
          ))}
        </StaggerGrid>
      </section>

      {/* ── Skills explorer ──────────────────────────────── */}
      <section className="relative py-20 px-6 bg-secondary/40">
        <div className="max-w-5xl mx-auto">
          <SectionTitle
            eyebrow="Skills explorer"
            title="What I work with"
            subtitle="Pick a skill to see where I've used it. Matching roles and projects light up below."
          />

          <FadeUp>
            <div className="flex flex-wrap gap-2 mb-6" role="tablist" aria-label="Skill categories">
              {(["All", ...SKILL_CATEGORIES] as const).map((c) => (
                <button
                  key={c}
                  type="button"
                  role="tab"
                  aria-selected={category === c}
                  onClick={() => setCategory(c)}
                  className={cn(
                    "px-4 py-2 rounded-full text-sm font-medium transition-all duration-150",
                    category === c
                      ? "text-foreground bg-foreground/10"
                      : "text-muted-foreground hover:text-foreground hover:bg-foreground/5",
                  )}
                >
                  {c}
                </button>
              ))}
            </div>

            <div className="rounded-[28px] glass border border-foreground/8 p-5 sm:p-7">
              <div className="flex flex-wrap gap-2">
                {visibleSkills.map((s) => (
                  <SkillChip
                    key={s.name}
                    name={s.name}
                    active={selectedSkill === s.name}
                    dimmed={!!selectedSkill}
                    count={usage.get(s.name)?.length || undefined}
                    onClick={() => toggleSkill(s.name)}
                  />
                ))}
              </div>

              <AnimatePresence mode="wait">
                {selectedSkill ? (
                  <motion.div
                    key={selectedSkill}
                    initial={{ opacity: 0, y: 6 }}
                    animate={{ opacity: 1, y: 0 }}
                    exit={{ opacity: 0, y: -6 }}
                    transition={{ duration: 0.2 }}
                    className="mt-6 pt-5 border-t border-foreground/8 flex flex-col sm:flex-row sm:items-center gap-3 justify-between"
                  >
                    <p className="text-sm text-muted-foreground">
                      <span className="font-semibold text-foreground">{selectedSkill}</span>
                      {(usage.get(selectedSkill)?.length ?? 0) > 0 ? (
                        <> — used at {usage.get(selectedSkill)!.join(", ")}.</>
                      ) : (
                        <> — from coursework and self-study.</>
                      )}
                    </p>
                    <button
                      type="button"
                      onClick={() => setSelectedSkill(null)}
                      className="self-start sm:self-auto inline-flex items-center gap-1 text-sm font-medium text-primary hover:underline"
                    >
                      <X className="w-4 h-4" /> Clear
                    </button>
                  </motion.div>
                ) : (
                  <motion.p
                    key="hint"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={{ opacity: 0 }}
                    className="mt-6 pt-5 border-t border-foreground/8 text-sm text-muted-foreground"
                  >
                    The number on each skill is how many roles and projects below use it.
                  </motion.p>
                )}
              </AnimatePresence>
            </div>
          </FadeUp>
        </div>
      </section>

      {/* ── Experience ───────────────────────────────────── */}
      <section className="py-20 px-6">
        <div className="max-w-4xl mx-auto">
          <SectionTitle eyebrow="Experience" title="Where I've built things" />
          <div className="relative">
            <div className="absolute left-[6px] top-2 bottom-2 w-px bg-foreground/10" aria-hidden />
            <div className="space-y-6">
              {EXPERIENCE.map((item) => (
                <FadeUp key={item.id}>
                  <ExperienceCard item={item} selectedSkill={selectedSkill} onSkill={pickFromCard} />
                </FadeUp>
              ))}
            </div>
          </div>
        </div>
      </section>

      {/* ── Projects ─────────────────────────────────────── */}
      <section className="py-20 px-6 bg-secondary/40">
        <div className="max-w-5xl mx-auto">
          <SectionTitle
            eyebrow="Selected projects"
            title="Case studies you can explore"
            subtitle="Every project has a live dashboard or a written case study on this site."
          />
          <StaggerGrid className="grid grid-cols-1 md:grid-cols-2 gap-4 sm:gap-5">
            {PROJECTS.map((p) => {
              const matches = selectedSkill ? p.skills.includes(selectedSkill) : true;
              return (
                <StaggerItem key={p.title}>
                  <Link
                    href={p.href}
                    className={cn(
                      "group block h-full rounded-[24px] glass border border-foreground/8 p-6 sm:p-7 no-underline",
                      "transition-all duration-300 hover:-translate-y-1 hover:border-primary/30",
                      !matches && "opacity-40",
                      selectedSkill && matches && "border-primary/40 shadow-[0_0_28px_rgba(0,122,255,0.12)]",
                    )}
                  >
                    <p className="text-[11px] font-bold uppercase tracking-[0.1em] text-primary">{p.eyebrow}</p>
                    <h3 className="mt-2 text-lg font-semibold tracking-[-0.02em] text-foreground">{p.title}</h3>
                    <p className="mt-2 text-sm text-muted-foreground leading-relaxed">{p.summary}</p>
                    <div className="mt-4 flex flex-wrap gap-1.5">
                      {p.skills.map((s) => (
                        <span
                          key={s}
                          className={cn(
                            "px-2.5 py-1 rounded-full text-[11px] font-medium border",
                            s === selectedSkill ? "bg-primary text-white border-primary" : "border-foreground/10 text-muted-foreground",
                          )}
                        >
                          {s}
                        </span>
                      ))}
                    </div>
                    <span className="mt-5 inline-flex items-center gap-1 text-sm font-medium text-primary">
                      View project <ArrowRight className="w-4 h-4 transition-transform group-hover:translate-x-0.5" />
                    </span>
                  </Link>
                </StaggerItem>
              );
            })}
          </StaggerGrid>
        </div>
      </section>

      {/* ── Education, certifications, speaking ─────────── */}
      <section className="py-20 px-6">
        <div className="max-w-5xl mx-auto">
          <SectionTitle eyebrow="Credentials" title="Education & certifications" />

          <div className="grid grid-cols-1 lg:grid-cols-5 gap-5">
            {/* Education + speaking */}
            <div className="lg:col-span-2 space-y-5">
              <FadeUp>
                <div className="rounded-[24px] glass border border-foreground/8 p-6 sm:p-7">
                  <div className="flex items-center gap-2 mb-5">
                    <GraduationCap className="w-5 h-5 text-primary" />
                    <h3 className="font-semibold text-foreground">Education</h3>
                  </div>
                  <ul className="space-y-5">
                    {EDUCATION.map((ed) => (
                      <li key={ed.degree}>
                        <div className="flex items-baseline justify-between gap-3">
                          <p className="text-sm font-semibold text-foreground">{ed.degree}</p>
                          <span className="text-xs text-muted-foreground shrink-0">{ed.date}</span>
                        </div>
                        <p className="text-xs text-muted-foreground mt-0.5">{ed.school}</p>
                      </li>
                    ))}
                  </ul>
                </div>
              </FadeUp>

              <FadeUp delay={0.05}>
                <div className="rounded-[24px] glass border border-foreground/8 p-6 sm:p-7">
                  <div className="flex items-center gap-2 mb-5">
                    <Mic className="w-5 h-5 text-primary" />
                    <h3 className="font-semibold text-foreground">Speaking</h3>
                  </div>
                  {SPEAKING.map((s) => (
                    <div key={s.event}>
                      <p className="text-xs font-bold uppercase tracking-[0.08em] text-muted-foreground">{s.event}</p>
                      <p className="mt-1 text-sm font-semibold text-foreground">&ldquo;{s.title}&rdquo;</p>
                      <p className="mt-1 text-xs text-muted-foreground leading-relaxed">{s.note}</p>
                    </div>
                  ))}
                </div>
              </FadeUp>
            </div>

            {/* Certifications */}
            <FadeUp className="lg:col-span-3" delay={0.08}>
              <div className="h-full rounded-[24px] glass border border-foreground/8 p-6 sm:p-7">
                <div className="flex items-center gap-2 mb-5">
                  <Award className="w-5 h-5 text-primary" />
                  <h3 className="font-semibold text-foreground">Certifications</h3>
                </div>
                <ul className="divide-y divide-foreground/8">
                  {CERTIFICATIONS.map((c) => (
                    <li key={c.title} className="py-4 first:pt-0 last:pb-0 flex items-start justify-between gap-4">
                      <div>
                        <p className="text-sm font-semibold text-foreground leading-snug">{c.title}</p>
                        <p className="text-xs text-muted-foreground mt-1">
                          {c.issuer} · {c.date}
                        </p>
                      </div>
                      {c.verify && (
                        <a
                          href={c.verify}
                          target="_blank"
                          rel="noopener noreferrer"
                          className="shrink-0 inline-flex items-center gap-1 px-3 py-1.5 rounded-full glass-blue text-primary text-xs font-semibold no-underline hover:shadow-[0_0_16px_rgba(0,122,255,0.25)] transition-shadow"
                        >
                          Verify <ExternalLink className="w-3 h-3" />
                        </a>
                      )}
                    </li>
                  ))}
                </ul>
              </div>
            </FadeUp>
          </div>
        </div>
      </section>

      {/* ── CTA ──────────────────────────────────────────── */}
      <section className="px-6 pb-28">
        <div className="max-w-5xl mx-auto">
          <FadeUp>
            <div className="rounded-[32px] glass border border-foreground/8 p-8 sm:p-14 flex flex-col sm:flex-row items-center justify-between gap-8">
              <div className="space-y-2 text-center sm:text-left">
                <div className="inline-flex items-center gap-2 text-primary">
                  <Sparkles className="w-4 h-4" />
                  <Briefcase className="w-4 h-4" />
                </div>
                <h3 className="text-2xl font-bold tracking-[-0.03em] text-foreground">Hiring for data or AI?</h3>
                <p className="text-muted-foreground text-sm max-w-sm">
                  I&apos;m happy to share a tailored CV and walk you through any of these projects.
                </p>
              </div>
              <a
                href={`mailto:${PROFILE.email}?subject=Resume%20request`}
                className="inline-flex items-center gap-2 shrink-0 px-7 py-3.5 rounded-full bg-primary text-white text-sm font-semibold transition-all duration-200 hover:shadow-[0_0_24px_rgba(0,122,255,0.40)] hover:-translate-y-px active:scale-95 no-underline"
              >
                Request my CV <ArrowRight className="w-4 h-4" />
              </a>
            </div>
          </FadeUp>
        </div>
      </section>
    </PageTransition>
  );
}

import type { Metadata } from "next";
import { ResumeView } from "./resume-view";

export const metadata: Metadata = {
  title: "Resume — Joshua Sánchez",
  description:
    "Interactive resume: data science, forecasting and applied AI (agents, LLMs, MCP). Experience, skills explorer, projects and verified MIT certificates.",
};

export default function ResumePage() {
  return <ResumeView />;
}

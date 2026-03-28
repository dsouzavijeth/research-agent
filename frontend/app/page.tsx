"use client";

import { CopilotSidebar } from "@copilotkit/react-ui";

export default function HomePage() {
  return (
    <main className="page">
      <div className="hero">
        <h1>Research Assistant</h1>
        <p>
          Ask the assistant to research a topic, summarize findings, and draft a report.
        </p>

        <div className="examples">
          <div className="card">
            <h3>Try prompts</h3>
            <ul>
              <li>Research the latest developments in battery recycling.</li>
              <li>Summarize recent progress in solid-state batteries.</li>
              <li>Research green hydrogen and write a short report.</li>
            </ul>
          </div>
        </div>
      </div>

      <CopilotSidebar
        defaultOpen={true}
        clickOutsideToClose={false}
        labels={{
          title: "Research Assistant",
          initial:
            "Hi — give me a topic to research, and I’ll help gather and summarize it.",
        }}
        instructions="You are a helpful research supervisor connected to specialized research and writing agents."
      />
    </main>
  );
}

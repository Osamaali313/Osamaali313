<!-- Built with the Phosphor design system. Visual sources: .github/visuals. Data assets are refreshed daily by .github/workflows/refresh-assets.yml -->

<h1 align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/hero.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/hero.svg">
  <img src="./assets/dark/hero.svg" alt="Syed Osama Ali. Agents, fine-tuned LLMs and the harnesses around them. CTO at Attimo." width="100%">
</picture>
</h1>

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/badges.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/badges.svg">
  <img src="./assets/dark/badges.svg" alt="CTO at Attimo. Focus: LLMs, agentic AI, fine-tuning, agent harnesses." height="34">
</picture>
</p>

<p align="center">
  CTO at <b>Attimo Technologies</b>, UK-incorporated and engineering from Ankara, backed by <b>UCL Hatchery</b> at BaseKX, King's Cross.<br>
  I build language-model systems end to end: agent loops, fine-tuned models and the harnesses that keep them honest.
</p>

<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/h1-agents.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/h1-agents.svg">
  <img src="./assets/dark/h1-agents.svg" alt="Section 01: Agentic systems" width="100%">
</picture>
</h2>

An agent is a loop: observe, plan, act, verify. Most of the engineering sits around the loop, in the context it reads, the tools it may call, the budget it runs under and a check that is allowed to say no.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/agent-loop.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/agent-loop.svg">
  <img src="./assets/dark/agent-loop.svg" alt="Agent loop. Observe, plan, act and verify repeat around a harness that owns the loop, the context and the tools." width="100%">
</picture>

Multi-agent systems split that work between specialists. An orchestrator routes tasks to workers, each worker uses its own tools, and a judge scores the result and sends failures back for another pass.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/multi-agent.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/multi-agent.svg">
  <img src="./assets/dark/multi-agent.svg" alt="Multi-agent system. An orchestrator dispatches four worker agents, each using a tool; a judge scores the output and feeds failures back." width="100%">
</picture>

**Project: [PACT](https://github.com/Osamaali313/pact-protocol)** is a wire protocol for agent-to-agent and human-to-agent communication. Negotiate the schema once, ship values only, enforce the reply and fail closed. Python, TypeScript and Rust, currently a research preview.

<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/h2-finetune.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/h2-finetune.svg">
  <img src="./assets/dark/h2-finetune.svg" alt="Section 02: Fine-tuning" width="100%">
</picture>
</h2>

Fine-tuning is a data and evaluation problem before it is a training problem. Curate the examples, train a small adapter, then judge the result against the base model on cases you trust, and only then serve it.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/finetune.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/finetune.svg">
  <img src="./assets/dark/finetune.svg" alt="Fine-tuning pipeline: data, curate, train, evaluate, serve, with an illustrative training-loss curve and a base versus tuned comparison." width="100%">
</picture>

<sub>The curve and bars are illustrative shapes, not measured results.</sub>

**Project: [GeneLens Qwen](https://github.com/Osamaali313/genelens-qwen)** is an offline DNA promoter specialist: a Qwen3-4B-Base LoRA trained with Unsloth, shipped with a private desktop app. The repository reports a test MCC of 0.711 against 0.092 for the zero-shot model. Research use only.

<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/h3-harness.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/h3-harness.svg">
  <img src="./assets/dark/h3-harness.svg" alt="Section 03: Agent harnesses" width="100%">
</picture>
</h2>

The harness is everything around the model: the interface, the orchestrator, tools and MCP servers, memory, model routing, and the evals and guardrails that keep it honest. It is also where reliability and cost are won or lost.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/harness-stack.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/harness-stack.svg">
  <img src="./assets/dark/harness-stack.svg" alt="Agent harness architecture: interface, orchestrator, tools and MCP, memory and context, model layer, evals and guardrails, with observability on the side." width="100%">
</picture>

Every step becomes a trace. A trace is how you find the failing case, replay it and prove the fix.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/agent-trace.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/agent-trace.svg">
  <img src="./assets/dark/agent-trace.svg" alt="Illustrative agent run trace: plan, two tool calls, a judge that finds a failing case, a retry and a final answer." width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/capabilities.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/capabilities.svg">
  <img src="./assets/dark/capabilities.svg" alt="Capabilities: LLMs, agentic AI, fine-tuning and agent harnesses." width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/stack.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/stack.svg">
  <img src="./assets/dark/stack.svg" alt="Stack: PyTorch, TensorFlow, scikit-learn, OpenCV, LLMs, RAG, GraphRAG, Knowledge graphs, Neo4j, multi-agent systems, Python, TypeScript, Rust, Go, JavaScript, Node.js, FastAPI, React, Next.js, Tailwind, PostgreSQL, Docker, GCP, Git." width="100%">
</picture>

<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/h4-signal.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/h4-signal.svg">
  <img src="./assets/dark/h4-signal.svg" alt="Section 04: Signal" width="100%">
</picture>
</h2>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/stats.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/stats.svg">
  <img src="./assets/dark/stats.svg" alt="GitHub statistics: stars earned, commits in the last twelve months, pull requests, issues and repositories contributed to." width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/langs.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/langs.svg">
  <img src="./assets/dark/langs.svg" alt="Most used languages by code size, notebooks excluded, with official logos for Python, TypeScript, JavaScript, Rust, Go, Next.js, Node.js, React, FastAPI, PostgreSQL, Docker and PyTorch." width="100%">
</picture>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/heatmap.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/heatmap.svg">
  <img src="./assets/dark/heatmap.svg" alt="Contribution heatmap for the last twelve months. A scan beam lights the grid and an agent path links the busiest days." width="100%">
</picture>

<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/h5-writing.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/h5-writing.svg">
  <img src="./assets/dark/h5-writing.svg" alt="Section 05: Writing" width="100%">
</picture>
</h2>

- [**Enhancing AI Model Accuracy With RAG**](http://www.osamaali.tech/2024/07/ragforaccuracy.html): a deep dive into Retrieval-Augmented Generation.

More at **[osamaali.tech](http://www.osamaali.tech/)**.

<h2>
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/h6-connect.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/h6-connect.svg">
  <img src="./assets/dark/h6-connect.svg" alt="Section 06: Connect" width="100%">
</picture>
</h2>

<p align="center">
  <a href="https://www.linkedin.com/in/syed-osama-ali-shah-a74a23215"><picture>  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/btn-linkedin.svg">  <source media="(prefers-color-scheme: light)" srcset="./assets/light/btn-linkedin.svg">  <img src="./assets/dark/btn-linkedin.svg" alt="LinkedIn" height="34"></picture></a>
  <a href="https://twitter.com/osamaali_72"><picture>  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/btn-x.svg">  <source media="(prefers-color-scheme: light)" srcset="./assets/light/btn-x.svg">  <img src="./assets/dark/btn-x.svg" alt="X / Twitter" height="34"></picture></a>
  <a href="mailto:s.osamaali72@gmail.com"><picture>  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/btn-mail.svg">  <source media="(prefers-color-scheme: light)" srcset="./assets/light/btn-mail.svg">  <img src="./assets/dark/btn-mail.svg" alt="Email" height="34"></picture></a>
  <a href="http://www.osamaali.tech/"><picture>  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/btn-blog.svg">  <source media="(prefers-color-scheme: light)" srcset="./assets/light/btn-blog.svg">  <img src="./assets/dark/btn-blog.svg" alt="Blog" height="34"></picture></a>
  <a href="https://calendly.com/s-osamaali72/30min"><picture>  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/btn-book.svg">  <source media="(prefers-color-scheme: light)" srcset="./assets/light/btn-book.svg">  <img src="./assets/dark/btn-book.svg" alt="Book a 30 minute call" height="34"></picture></a>
</p>

<p align="center">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/dark/footer.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/light/footer.svg">
  <img src="./assets/dark/footer.svg" alt="Build the loop. Measure it. Ship it." width="100%">
</picture>
</p>

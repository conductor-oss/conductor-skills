<p align="center">
  <img src="assets/conductor.png" alt="Conductor" width="120">
</p>

<h1 align="center">Conductor Skills</h1>

<p align="center">
  <b>Build durable AI agents and agentic workflows by describing them.</b><br>
  <a href="#agents-in-the-sdk-you-already-use">Create agents</a> with LangChain, LangGraph, Google ADK, OpenAI Agents, or the Conductor SDK.<br>
  <a href="#orchestrate-agents-and-mcp-tools">Orchestrate agents and MCP tools</a> from one workflow.
</p>

<p align="center">
  <a href="https://github.com/conductor-oss/conductor">Conductor</a> is the open-source durable execution engine for agents and workflows, created at Netflix.<br>
  This skill teaches Claude Code, Cursor, Codex, Gemini CLI, GitHub Copilot, and <a href="#supported-coding-agents">seven more coding agents</a> to build, deploy, and operate all of it.
</p>

<p align="center">
  <a href="https://github.com/conductor-oss/conductor">
    <img src="https://img.shields.io/github/stars/conductor-oss/conductor?style=social" alt="Star Conductor">
  </a>
  &nbsp;&middot;&nbsp;
  <a href="https://www.npmjs.com/package/@conductor-oss/conductor-skills">
    <img src="https://img.shields.io/npm/v/@conductor-oss/conductor-skills?label=npm" alt="npm version">
  </a>
  &nbsp;&middot;&nbsp;
  <a href="https://join.slack.com/t/orkes-conductor/shared_invite/zt-4gilmdmpj-Fu_PxACC60BG4ctur8OeDg">
    <img src="https://img.shields.io/badge/Slack-Join%20Community-4A154B?logo=slack" alt="Join Slack">
  </a>
  &nbsp;&middot;&nbsp;
  <a href="https://github.com/conductor-oss/conductor-skills/blob/main/LICENSE.txt">
    <img src="https://img.shields.io/badge/License-Apache_2.0-blue.svg" alt="License">
  </a>
</p>

<p align="center">
  <a href="#quick-start"><b>Install with one command</b></a>
  &nbsp;&middot;&nbsp;
  <a href="#3-build-an-agent"><b>Build your first agent</b></a>
  &nbsp;&middot;&nbsp;
  <a href="https://developer.orkescloud.com/"><b>Try Conductor free</b></a>
  &nbsp;&middot;&nbsp;
  <a href="https://github.com/conductor-oss/conductor"><b>⭐ Star Conductor</b></a>
</p>

---

## Quick start

Three steps: install the skill, connect a server, ask for an agent.

### 1. Install the skill

```bash
npx @conductor-oss/conductor-skills --all
```

This finds every [supported coding agent](#supported-coding-agents) on your machine and installs the skill for each one. Restart your coding agent afterwards so it loads the skill.

**Claude Code users** can install from inside a session instead:

```shell
/plugin marketplace add conductor-oss/conductor-skills
/plugin install conductor@conductor-skills
```

No Node.js, or want a single coding agent or a single project? See [install options](#install-options).

### 2. Connect to Conductor

Pick the row that matches where you are and paste the prompt into your coding agent. In Claude Code, `/conductor-setup` starts the same flow.

| You have | Tell your coding agent | What happens |
|---|---|---|
| Nothing yet | `Set up Conductor` | Sets up the `conductor` CLI and two profiles: `developer` for the free hosted [Developer Edition](https://developer.orkescloud.com/), and `localhost`. You sign in and type your access key into the CLI prompt yourself, so your coding agent never sees it. |
| A laptop with Node.js and Java | `Set up Conductor with a local server` | Runs `conductor server start`. The server and its UI come up at `http://localhost:8080`. See the [prerequisites](https://github.com/conductor-oss/conductor#get-running-in-60-seconds). |
| A Conductor server already | `Connect to my Conductor server at https://your-host/api` | Works with OSS and Orkes. The skill checks which one it is and asks for credentials only if the server requires them. |

### 3. Build an agent

```text
Build a Python agent that answers weather questions using a tool that calls the free Open-Meteo API. Run it with "Is it warmer in Tokyo or London right now?" and show me each step it took.
```

Your coding agent writes a Conductor Agent with tests, runs it, and links you to the run in the Conductor UI. The agent is plain code:

```python
from conductor.ai.agents import Agent, AgentRuntime, tool

@tool
def get_weather(city: str) -> dict:
    """Return the current weather for a city."""
    ...

agent = Agent(
    name="weather_agent",
    model="openai/gpt-4o-mini",
    instructions="Answer weather questions with get_weather.",
    tools=[get_weather],
    max_turns=10,
)

with AgentRuntime() as runtime:
    runtime.run(agent, "Is it warmer in Tokyo or London right now?").print_result()
```

Conductor compiles that into a workflow, so every model call and tool call is a saved, retryable step that you can inspect.

**Prefer LangChain, LangGraph, Google ADK, or OpenAI Agents?** Name it in the prompt, for example *"Build a LangGraph agent that…"*. The [SDK table](#agents-in-the-sdk-you-already-use) lists every option.

**One prerequisite:** the server calls the model, so it needs an LLM provider key. For a local server, export `OPENAI_API_KEY`, `ANTHROPIC_API_KEY`, or `GEMINI_API_KEY` in the shell that runs `conductor server start`. On Orkes, ask your coding agent to create the integration. The key stays on the server and never goes into agent code. The skill checks which providers are configured before it writes anything.

**No LLM key yet?** This workflow needs none, because its HTTP calls and comparison are built-in Conductor tasks:

```text
Create a workflow that gets the current weather for San Francisco, Tokyo, and London in parallel from the free Open-Meteo API, then returns the warmest city. Run it, then show me the result and a diagram.
```

Then keep going in plain English:

- *"Add a tool that emails the forecast, and require my approval before it sends"*
- *"Deploy the agent and call it from a workflow that runs every weekday at 7am"*
- *"Run it in parallel with a second agent and combine their answers"*
- *"Show me what the agent did on its last run, step by step"*

**It worked?** ⭐ [Star Conductor](https://github.com/conductor-oss/conductor) so other developers can find it, then pick your next build below.

---

## What you can ask for

There are no commands to memorize. Describe the outcome, and the skill picks the Conductor feature that fits.

### Agents, in the SDK you already use

A Conductor Agent is code that Conductor runs durably. Write it with the Conductor SDK or with the agent framework your team already uses. The skill scaffolds new agents in any of these, and it moves existing ones onto Conductor.

| Agent SDK | Python | TypeScript | Java | C# |
|---|---|---|---|---|
| Conductor SDK | Yes | Yes | Yes | Yes |
| LangChain | Yes | Yes | LangChain4j | — |
| LangGraph | Yes | Yes | LangGraph4j | — |
| Google ADK | Yes | Yes | Yes | Builder |
| OpenAI Agents SDK | Yes | Yes | Builder | Builder |
| Claude Agent SDK | Yes | Model only | — | — |
| Vercel AI SDK | — | Yes | — | — |
| Semantic Kernel | — | — | — | Yes |

"Builder" is a Conductor builder that mirrors the framework's API. "Model only" is the `ClaudeCode` model class on a Conductor SDK agent. The C# agent packages are a preview. Install commands and limits for every cell are in the [agent SDK reference](skills/conductor/references/agent-sdks.md). When a combination is not supported, the skill says so and offers the nearest one that is.

Your framework code stays almost as it is, and the change is usually one to three lines. With LangGraph, you hand the graph to Conductor's runtime:

```python
from conductor.ai.agents import AgentRuntime
from langchain_openai import ChatOpenAI
from langgraph.prebuilt import create_react_agent

graph = create_react_agent(
    ChatOpenAI(model="gpt-4o-mini", temperature=0),
    tools=[lookup_order],  # your existing LangChain tools
    name="support_agent",
)

with AgentRuntime() as runtime:
    runtime.run(graph, "Where is order 123?").print_result()
```

Conductor compiles most framework agents into a step-by-step workflow, so each model call and tool call is its own saved step. Custom LangGraph state graphs and Claude Agent SDK agents run whole inside one worker task instead. Whatever an agent was written with, it is deployed by name and called from a workflow with the same `AGENT` task.

| Ask your coding agent | What you get |
|---|---|
| *"Build a LangGraph agent in Python that answers order questions with a lookup_order tool, and run it on Conductor"* | A new agent written with LangGraph's own API and run durably by Conductor. The same request works for LangChain, Google ADK, OpenAI Agents, and the other SDKs in the table. |
| *"We use Google ADK. Get our LlmAgent and its sub-agent running on Conductor"* | Your existing agent on Conductor, usually with a one-to-three-line change. ADK sub-agents and OpenAI Agents handoffs carry over. |
| *"Build a Python agent that looks up orders and issues refunds only after a human approves"* | A [Conductor SDK agent](https://docs.conductor-oss.org/devguide/ai/conductor-agents.html) in Python, TypeScript, Java, or C#, with tools, a turn limit, tests, and an approval gate on the refund tool. |
| *"Build a support agent that hands off to billing, technical, and sales specialists"* | A multi-agent system built on one of nine strategies, including handoff, router, parallel, swarm, and plan-and-execute. |
| *"Write mock_run tests for support_agent that prove it never calls issue_refund without lookup_order"* | Offline tests that assert on the agent's tool calls, with no server and no model call. |
| *"Deploy support_agent and start serving its tools"* | A named, versioned agent that any workflow can call, plus the worker process that serves its tools. |

### Orchestrate agents and MCP tools

An agent is one kind of step. A Conductor workflow puts agents, MCP tools, models, services, and people in one durable graph that decides what runs next, retries failures, and records every result.

```text
                ┌── researcher (AGENT) ──┐
brief ── FORK ──┤                        ├── JOIN ── approve (HUMAN) ── create_issue (CALL_MCP_TOOL)
                └── critic (AGENT) ──────┘
```

That workflow is one prompt:

```text
Create a workflow that runs the researcher and critic agents in parallel on the same brief, waits for my approval, then files the result with the create_issue tool on our MCP server at https://tools.example.com/mcp.
```

| Ask your coding agent | What you get |
|---|---|
| *"Run researcher and critic in parallel on the same brief, then have writer synthesize both outputs"* | `AGENT` tasks fanned out, joined, and chained like any other task. Each agent run is its own execution that you can inspect. |
| *"Add an AGENT task to order-processing that calls support_agent and pauses for a human if it asks a question"* | An agent as one step in a business process, with a `HUMAN` task that collects the answer and resumes the same run. |
| *"Give support_agent the get_weather tool from our MCP server at http://localhost:3001/mcp"* | An agent that calls MCP tools as durable steps, with no worker process to run for them. |
| *"Build me an AI agent workflow that lists MCP tools, picks one, calls it, and summarizes the result"* | A declarative pipeline of native tasks: `LIST_MCP_TOOLS`, an LLM plan, `CALL_MCP_TOOL`, and an LLM summary. There is no agent code and no extra process to run. |
| *"Have release_manager call changelog_writer as a tool and keep control of the conversation"* | One agent calling another as a tool and getting the result back. |
| *"Call the currency agent at https://agents.example.com from my workflow"* | A remote agent called over A2A. Agents hosted on Microsoft Foundry, OpenAI Assistants, or AWS Bedrock are called with the same `AGENT` task. |
| *"Create a RAG workflow that searches my Pinecone index and answers questions with sources"* | Vector search and a grounded answer with sources, built from native LLM tasks. |

For agents, MCP and OpenAPI tool discovery is deny-all by default: the Conductor server only reaches origins on its outbound allow-list.

### Workflows and operations

Agents run as Conductor workflows, so everything the skill does for a workflow also applies to an agent run.

| Ask your coding agent | What you get |
|---|---|
| *"Create a workflow that calls the GitHub API for open issues and posts a summary to Slack"* | A versioned workflow definition, registered and run. Every completed step is saved, so a crash or a deploy resumes the run instead of restarting it. |
| *"Add an approval step before the payment task"* | A `HUMAN` or `WAIT` task. The run can wait days for a signal and holds no threads while it waits. |
| *"Why did wf-789 fail?"* then *"Retry all failed executions of order-processing from today"* | The failed task, its error, and its retry count, followed by a batch retry. |
| *"What is agent execution abc-123 waiting on?"* then *"Approve it"* | The pending tool call, then an explicit approval or a denial with a reason. |
| *"Schedule nightly_digest to run at 2am UTC with prompt 'Summarize yesterday'"* | A cron schedule for an agent or a workflow. Schedules are part of Conductor OSS. |
| *"Review support_agent for production readiness"* | Findings graded CRITICAL, WARN, or INFO against a [40-rule checklist](skills/conductor/references/optimization.md) covering structure, reliability, performance, security, and agents. |
| *"Scaffold a Go worker for the charge_card task"* | A worker in Python, TypeScript, Java, or Go from built-in patterns, or in C#, Ruby, or Rust from the official SDK docs, pinned to the SDK's current release. |
| *"Show me a diagram of the order-processing workflow"* | A Mermaid flowchart and a link to the workflow in the Conductor UI. |

Want more? The [prompt cookbook](#prompt-cookbook) has dozens more, grouped by task.

In Claude Code, five slash commands give you guided entry points. Everything else works through plain English.

| Command | Purpose |
|---------|---------|
| `/conductor` | Menu of commands and example requests |
| `/conductor-setup` | First-time setup: CLI, server, auth |
| `/conductor-scaffold-agent` | Scaffold, test, deploy, and wire up a Conductor Agent |
| `/conductor-scaffold-worker` | Generate a worker stub in your language |
| `/conductor-optimize` | Review a workflow or agent against the checklist |

---

## Why Conductor

An agent run is a long chain of model calls, tool calls, and waits for people, and any step can fail. Conductor saves every completed step, so a crash, a deploy, or a wait of weeks resumes the run from where it stopped instead of starting over and repeating model calls it already made.

<p align="center">
  <img src="https://raw.githubusercontent.com/conductor-oss/conductor/main/docs/assets/images/conductor-crash-resume.gif" width="880" alt="A Conductor run survives a server crash: the server is killed while a worker holds a task, restarted, and the run resumes and completes">
</p>

| | |
|---|---|
| **Agents on both levels** | Inside an agent, a model orchestrates tools, including MCP tools. Around the agents, a workflow orchestrates them. Conductor runs both durably, with native LLM, MCP, and A2A tasks. |
| **Your framework or ours** | Write agents with the Conductor SDK in Python, Java, TypeScript, or C#, or with LangChain, LangGraph, Google ADK, OpenAI Agents, Vercel AI, the Claude Agent SDK, or Semantic Kernel. |
| **Durable by default** | Every completed step is saved. After a crash, deploy, or restart, the run resumes from its last step. [How it works](https://docs.conductor-oss.org/architecture/durable-execution.html) |
| **Waits cost nothing** | A human approval, a timer, or an external signal can wait for days or months. The run sits in storage and holds no threads. |
| **Failure handling is configuration** | Retries, backoff, timeouts, and compensation are settings on each task, not code you write around every call. |
| **Every run is inspectable** | See each step's input, output, timing, and retries in the UI or the API, down to each model call and tool call. Pause, resume, retry, rerun, restart, or terminate any run. |
| **Yours to run** | Apache 2.0 and self-hosted, with workers in Java, Python, Go, JavaScript, C#, Ruby, or Rust. |

<p align="center">
  <a href="https://github.com/conductor-oss/conductor"><b>⭐ Star Conductor on GitHub</b></a>
  &nbsp;&middot;&nbsp;
  <a href="https://docs.conductor-oss.org/"><b>Read the docs</b></a>
  &nbsp;&middot;&nbsp;
  <a href="https://docs.conductor-oss.org/quickstart/first-agent.html"><b>Build your first agent</b></a>
</p>

---

## Guardrails

The skill is strict about the things that go wrong when a coding agent drives infrastructure and when an AI agent runs unattended.

- **Agents get limits.** Conductor SDK agents get an explicit model, a turn limit, and required approval on any tool that writes. Framework agents, whose builders take no turn limit, are bounded with timeouts on the caller. An approval is sent as an explicit approve or deny, never as a chat reply for the model to interpret.
- **Credentials stay out of the chat and out of agent code.** LLM provider keys live on the Conductor server. You type access keys into the CLI's own prompt or inject them as environment variables. The skill does not read profile files, echo values, or put secrets in command arguments. If you paste a secret into the chat, it refuses to use it and tells you to rotate it.
- **Nothing silently hangs.** Every time it deploys an agent or creates or updates a workflow, it checks which workers the run needs and tells you which ones are missing and which process must serve them.
- **It asks before it changes your machine or your cluster.** It runs no global `npm install` without a yes, and it waits for explicit confirmation before creating an integration or deleting a saved connection.
- **Built-in tasks before glue code.** It uses Conductor's native LLM, MCP, human-approval, and control-flow tasks instead of hand-rolled HTTP calls, so retries, auth, and observability come with them.
- **It checks OSS or Orkes first.** Before anything that differs between the two, such as auth, LLM providers, secrets, or webhooks, it asks the server which one it is.
- **It is tested.** 100+ [scenario evals](evaluations/README.md) run in CI, including cases where the right answer is to refuse.

---

## Prompt cookbook

Copy any of these into your coding agent, or use them as a starting point for your own.

<details>
<summary markdown="span"><b>Build agents: Conductor SDK, LangChain, LangGraph, Google ADK, and more</b> (or <code>/conductor-scaffold-agent</code>)</summary>

- *"Build a Python agent that looks up orders and issues refunds only after a human approves"*
- *"Scaffold a TypeScript support agent with a lookup_order tool and tests"*
- *"Build a LangGraph agent in Python that answers order questions with a lookup_order tool, and run it on Conductor"*
- *"We use Google ADK. Get our LlmAgent and its sub-agent running on Conductor"*
- *"Run my OpenAI Agents SDK app on Conductor with the fewest possible changes"*
- *"Port my LangGraph graph to run durably on Conductor"* — bridges: OpenAI Agents, Google ADK, LangChain, LangGraph, Vercel AI, Claude Agent SDK, LangChain4j, LangGraph4j, Semantic Kernel
- *"Turn my LangChain4j @Tool class into a Conductor agent called inventory_agent"*
- *"Build a Conductor agent called weather_bot that reuses my Vercel AI SDK tool() definitions as they are"*
- *"Build a support agent that hands off to billing, technical, and sales specialists"*
- *"Write mock_run tests for support_agent that prove it never calls issue_refund without lookup_order"*
- *"Show me what support_agent compiles to before I deploy it"*
- *"Deploy support_agent and start serving its tools"*

</details>

<details>
<summary markdown="span"><b>Orchestrate agents and MCP tools</b></summary>

- *"Run planner and researcher in parallel from one workflow"*
- *"Run researcher and critic in parallel on the same brief, then have writer synthesize both outputs"*
- *"Add an AGENT task to order-processing that calls support_agent and pauses for a human if it asks a question"*
- *"Give support_agent the get_weather tool from our MCP server at http://localhost:3001/mcp"*
- *"Build me an AI agent that lists MCP tools, picks one, and calls it"* — the canonical first-agent flow ([example](skills/conductor/examples/ai-agent-mcp.md))
- *"Have release_manager call changelog_writer as a tool and keep control of the conversation"*
- *"Add a HUMAN approval step before the agent calls any tool"*
- *"Call the currency agent at https://agents.example.com from my workflow"* — remote A2A

</details>

<details>
<summary markdown="span"><b>Agent operations</b></summary>

- *"Run support_agent with 'where is order 123' and stream it"*
- *"Show failed agent runs from the last hour"*
- *"What is agent execution abc-123 waiting on?"* → *"Approve it"* or *"Deny it — amount too high"*
- *"Cancel agent run abc-123, customer withdrew"*
- *"Schedule nightly_digest to run at 2am UTC with prompt 'Summarize yesterday'"*
- *"Review support_agent for production readiness"* *(or `/conductor-optimize support_agent`)*

</details>

<details>
<summary markdown="span"><b>LLM and RAG workflows</b></summary>

- *"Create a workflow that summarizes text with Claude"*
- *"Create a RAG workflow that searches my Pinecone index and answers questions with sources"* ([example](skills/conductor/examples/llm-rag.md))
- *"Build an autonomous agent loop that runs up to 10 think/act/observe iterations"* ([example](skills/conductor/examples/ai-agent-loop.md))
- *"Create a workflow that classifies support tickets with an OpenAI model and routes to the right queue"*
- *"Index this document into the knowledge base"* — using `LLM_INDEX_TEXT`
- *"Generate an image from a prompt with OpenAI's image model"* — using `GENERATE_IMAGE`

</details>

<details>
<summary markdown="span"><b>Setup and connect</b> (or <code>/conductor-setup</code>)</summary>

- *"Set up Conductor — I want to start a local server"*
- *"Connect to my Conductor server at https://developer.orkescloud.com/api"*
- *"Save my Conductor server config as a profile called production"*
- *"Switch to my staging Conductor profile"*
- *"How many workflows in dev vs prod?"*
- *"Is my server OSS or Orkes?"*

</details>

<details>
<summary markdown="span"><b>Create and run workflows</b></summary>

- *"Create a workflow that calls the GitHub API to get open issues and sends a Slack notification"*
- *"Create a FORK_JOIN workflow that fetches inventory and pricing in parallel"*
- *"Run the my-workflow workflow with input {\"userId\": 123}"*
- *"Run order-processing synchronously and wait until the approval step"*
- *"Run cleanup-workflow with correlation id daily-2026-05-11"*

</details>

<details>
<summary markdown="span"><b>Monitor and diagnose</b></summary>

- *"Show me all failed workflow executions from the last hour"*
- *"What's the status of execution abc-123?"*
- *"Why did wf-789 fail?"*
- *"Show me the running executions of order-processing"*

</details>

<details>
<summary markdown="span"><b>Manage running executions</b></summary>

- *"Retry all failed executions of my-workflow from today"*
- *"Pause the running execution xyz-456"*
- *"Terminate wf-123, customer cancelled"*
- *"Restart wf-456 on the latest workflow version"*
- *"Skip the email step in wf-789"*
- *"Jump wf-789 to fulfill_order"*

</details>

<details>
<summary markdown="span"><b>Human-in-the-loop</b></summary>

- *"Signal the wait task in execution abc-123 with approval: true"*
- *"Reject the wait task in wf-456 — don't retry"*
- *"What's blocking wf-789?"*

</details>

<details>
<summary markdown="span"><b>Schedule</b> (part of OSS)</summary>

- *"Schedule cleanup-workflow to run daily at 2am"*
- *"Schedule order-report every weekday at 9:30am"*
- *"Pause the cleanup schedule"*
- *"Show the last 50 scheduled cleanup runs"*

</details>

<details>
<summary markdown="span"><b>Modify a workflow</b></summary>

- *"Add an error-handling branch to the order-processing workflow"*
- *"Add a WAIT task before the payment step in my checkout workflow"*
- *"Convert the inline JS in compute_pricing to a worker"*
- *"Extract the fulfillment chunk into a sub-workflow"*

</details>

<details>
<summary markdown="span"><b>Review and optimize</b> (or <code>/conductor-optimize</code>)</summary>

- *"Review the order-processing workflow"*
- *"Optimize this workflow JSON — what should I fix?"* *(attach a file)*
- *"Audit weather-notification for missing timeouts and retries"*
- *"Make this workflow simpler"*
- *"Are there any secrets being passed through workflow input that shouldn't be?"*

</details>

<details>
<summary markdown="span"><b>Workers</b> (or <code>/conductor-scaffold-worker</code>)</summary>

- *"Write a Python worker that processes image thumbnails"*
- *"Write a TypeScript worker that validates email addresses"*
- *"Generate a Go worker that fetches data from a REST API and transforms the response"*
- *"Scaffold a Java worker for the charge_card task"*

</details>

<details>
<summary markdown="span"><b>Visualize</b></summary>

- *"Show me a diagram of the order-processing workflow"*
- *"Render the FORK_JOIN flow as a Mermaid chart"*

</details>

<details>
<summary markdown="span"><b>Connected Apps</b> (Orkes)</summary>

- *"Use my saved issue-tracker connection to fetch open issues and summarize them with an LLM"*
- *"Which S3 integrations can I use, and what is configured on receipts-test?"*
- *"Can I connect AWS Lambda to this cluster? Help me set it up"*
- *"Create a workflow that triggers a Lambda in Ohio and takes the ARN and payload as workflow inputs"*

</details>

<details>
<summary markdown="span"><b>Secret store, webhooks, AI integrations, prompt templates</b> (Orkes)</summary>

- *"Save STRIPE_KEY as a secret"*
- *"Create an OpenAI integration on our Orkes cluster with the key in OPENAI_API_KEY and register all its models"*
- *"Which AI integrations and models does our cluster have?"*
- *"Give the data-science group access to the openai-prod integration"*
- *"My LLM task works locally but fails on Orkes with 'integration not found' — fix it"*
- *"Save this system prompt as a template for openai-prod:gpt-4o-mini and use it in ticket-summary"*
- *"Why does Orkes say my prompt is not associated with integration openai-prod and model gpt-4o-mini?"*
- *"Create a GitHub webhook that triggers github_pr_handler"*
- *"List my webhooks"*

</details>

---

## Examples

Worked examples the skill reads before it builds something similar. They are also a good way to learn the patterns yourself.

**Full multi-agent systems**

| Example | Description |
|---------|-------------|
| [Software Society](skills/conductor/examples/agent-society/README.md) | A planning council works in parallel, then a development swarm hands failed work back for repair until a short brief becomes reviewed software. Every file write and test run waits for human approval. |
| [Bengaluru Writers' Room](skills/conductor/examples/bengaluru-writers-room/README.md) | 120 specialists split across OpenAI and Anthropic models, deployed as six phase-isolated agents and run from one durable workflow that ends at an approval-gated publisher. |

**Build agents**

| Example | Description |
|---------|-------------|
| [Build, deploy, and invoke an agent](skills/conductor/examples/agent-deploy-and-invoke.md) | SDK `Agent` + tools → run → deploy + serve → `AGENT` task → HITL → observe → schedule → cancel |
| [Agent code samples](skills/conductor/examples/agents/) | Conductor SDK agents in Python, TypeScript, Java, and C#, plus the same agent in LangChain, LangGraph, Google ADK, OpenAI Agents, the Claude Agent SDK, and the Vercel AI SDK |

**Orchestrate agents and MCP tools**

| Example | Description |
|---------|-------------|
| [AI Agent with MCP Tools](skills/conductor/examples/ai-agent-mcp.md) | List tools → plan → call → summarize (the canonical first-AI-agent tutorial) |
| [Fan out to specialist agents](skills/conductor/examples/workflows/agent-fork-specialists.json) | A `FORK_JOIN` runs two deployed agents in parallel and a `JOIN` collects both |
| [Approve an agent's tool call from a workflow](skills/conductor/examples/workflows/agent-approval-in-workflow.json) | A `HUMAN` task approves a gated tool, then the workflow waits for the agent run to finish |
| [Call a remote A2A agent](skills/conductor/examples/agent-a2a-remote.md) | `GET_AGENT_CARD` → `AGENT` a2a → multi-turn resume; expose a workflow as an A2A server |

**LLM and RAG workflows**

| Example | Description |
|---------|-------------|
| [Minimum LLM Workflow](skills/conductor/examples/llm-chat.md) | Single `LLM_CHAT_COMPLETE` — building block |
| [Multi-turn Chaining](skills/conductor/examples/llm-chaining.md) | OpenAI / Azure Responses API turns linked with `previousResponseId` — no message-history resend |
| [Autonomous Agent Loop](skills/conductor/examples/ai-agent-loop.md) | ReAct-pattern `DO_WHILE` loop until the LLM decides it's done |
| [RAG — Retrieval Augmented Generation](skills/conductor/examples/llm-rag.md) | Vector search + grounded LLM answer with sources |

**Workflow design patterns**

| Example | Description |
|---------|-------------|
| [FORK_JOIN Parallel Branches](skills/conductor/examples/fork-join.md) | Run independent tasks in parallel and converge with JOIN |
| [DO_WHILE Loop](skills/conductor/examples/do-while-loop.md) | Iteration counter via the self-reference pattern |
| [SUB_WORKFLOW Composition](skills/conductor/examples/sub-workflow.md) | Compose reusable child workflows under a parent |

**Operations**

| Example | Description |
|---------|-------------|
| [Create and Run a Workflow](skills/conductor/examples/create-and-run-workflow.md) | Define a workflow, register it, and execute it end-to-end |
| [Monitor and Retry](skills/conductor/examples/monitor-and-retry.md) | Search executions, diagnose failures, and batch-retry |
| [Signal a Wait Task](skills/conductor/examples/signal-wait-task.md) | Human-in-the-loop with WAIT tasks and external signals |
| [Review and Optimize](skills/conductor/examples/review-workflow.md) | Apply the optimization checklist to an existing workflow |

Raw JSON workflow definitions live in [skills/conductor/examples/workflows/](skills/conductor/examples/workflows/). Pass any of them directly to `conductor workflow create`.

---

## Supported coding agents

| Agent | `--agent` | Global install | Project install |
|-------|------|---------------|-----------------|
| [Claude Code](https://docs.anthropic.com/en/docs/claude-code) | `claude` | `~/.claude/skills/conductor/` plus the plugin, which adds the `/conductor*` slash commands | — |
| [Codex CLI](https://github.com/openai/codex) | `codex` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli) | `gemini` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [Cursor](https://cursor.com) | `cursor` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [GitHub Copilot](https://github.com/features/copilot) | `copilot` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [Amp](https://ampcode.com) | `amp` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [OpenCode](https://opencode.ai) | `opencode` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [Windsurf](https://codeium.com/windsurf) | `windsurf` | `~/.codeium/windsurf/memories/global_rules.md` | `.windsurf/skills/conductor/` |
| [Cline](https://github.com/cline/cline) | `cline` | `~/.cline/skills/conductor/` | `.cline/skills/conductor/` |
| [Aider](https://aider.chat) | `aider` | `~/.conductor-skills/` + `~/.aider.conf.yml` | `.conductor-skills/` + `.aider.conf.yml` |
| [Roo Code](https://github.com/RooCodeInc/Roo-Code) | `roo` | `~/.roo/rules/conductor.md` | `.roo/rules/conductor.md` |
| [Amazon Q](https://aws.amazon.com/q/developer/) | `amazonq` | — | `.amazonq/rules/conductor.md` |

- **Shared install.** Codex, Gemini, Cursor, GitHub Copilot, Amp, and OpenCode share one `.agents/skills/` directory. Installing any one of them writes it, and installing another points at the same copy. Uninstalling removes the shared directory only once every coding agent that uses it has been uninstalled.
- **Claude Code.** Restart your session after installing so it picks up the plugin.
- **Amp.** Verify the install with `amp skills list`. If Amp is already running in a thread, ask it to `Reload my skills` before you use the skill.
- **Amazon Q.** It has no global install. Run the installer with `--agent amazonq` from your project directory.

---

## Install options

The npm package, `install.sh`, and `install.ps1` are the same installer and take the same flags.

| Flag | PowerShell | What it does |
|------|------------|--------------|
| `--all` | `-All` | Detect every supported coding agent and install for each one, globally where it supports that. Re-run anytime; it only installs for newly detected ones. |
| `--agent <name>` | `-Agent <name>` | Install for one coding agent, in the current project |
| `--global` | `-Global` | With `--agent`, install for all of your projects |
| `--project-dir <path>` | `-ProjectDir <path>` | Install into a project other than the current directory |
| `--check` | `-Check` | Dry run: show what would be installed and change nothing |
| `--upgrade` | `-Upgrade` | Check for a newer version and upgrade what is installed |
| `--uninstall` | `-Uninstall` | Remove the installed skill files |
| `--force` | `-Force` | Overwrite existing files without prompting |

### With npm

```bash
npx @conductor-oss/conductor-skills --all --check         # dry run first
npx @conductor-oss/conductor-skills --agent cursor        # one coding agent, this project only
npx @conductor-oss/conductor-skills --agent amp --global  # one coding agent, all of your projects
npm install -g @conductor-oss/conductor-skills            # or keep the conductor-skills command installed
```

The npm package bundles all skill content, so it works offline once installed. That makes it a good fit for CI and dev containers.

### Without Node.js

**macOS / Linux**

```bash
curl -sSL https://conductor-oss.github.io/conductor-skills/install.sh | bash -s -- --all
```

**Windows (PowerShell)**

```powershell
irm https://conductor-oss.github.io/conductor-skills/install.ps1 -OutFile install.ps1; .\install.ps1 -All
```

**Windows (cmd)**

```cmd
powershell -c "irm https://conductor-oss.github.io/conductor-skills/install.ps1 -OutFile install.ps1; .\install.ps1 -All"
```

Replace `--all` or `-All` with any flag from the table, for example `--agent amazonq` or `-Agent amazonq`.

| Agent | Flag | Global install | Project install |
|-------|------|---------------|-----------------|
| [Claude Code](https://docs.anthropic.com/en/docs/claude-code) | `claude` | `~/.claude/skills/conductor/` + plugin (via `/plugin marketplace add` + `/plugin install`) — also adds `/conductor*` slash commands | — |
| [Codex CLI](https://github.com/openai/codex) | `codex` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli) | `gemini` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [Cursor](https://cursor.com) | `cursor` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [Windsurf](https://codeium.com/windsurf) | `windsurf` | `~/.codeium/windsurf/memories/global_rules.md` | `.windsurf/skills/conductor/` |
| [Cline](https://github.com/cline/cline) | `cline` | `~/.cline/skills/conductor/` | `.cline/skills/conductor/` |
| [GitHub Copilot](https://github.com/features/copilot) | `copilot` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [Aider](https://aider.chat) | `aider` | `~/.conductor-skills/` + `~/.aider.conf.yml` | `.conductor-skills/` + `.aider.conf.yml` |
| [Amazon Q](https://aws.amazon.com/q/developer/) | `amazonq` | — | `.amazonq/rules/conductor.md` |
| [Roo Code](https://github.com/RooVetGit/Roo-Code) | `roo` | `~/.roo/rules/conductor.md` | `.roo/rules/conductor.md` |
| [Amp](https://ampcode.com) | `amp` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [OpenCode](https://opencode.ai) | `opencode` | `~/.agents/skills/conductor/` | `.agents/skills/conductor/` |
| [IBM Bob](https://bob.ibm.com/) | `bob` | `~/.bob/skills/conductor/` | `.bob/skills/conductor/` |

### Upgrade

```bash
npx @conductor-oss/conductor-skills@latest --all --upgrade
```

```bash
curl -sSL https://conductor-oss.github.io/conductor-skills/install.sh | bash -s -- --all --upgrade
```

```powershell
irm https://conductor-oss.github.io/conductor-skills/install.ps1 -OutFile install.ps1; .\install.ps1 -All -Upgrade
```

To upgrade a single coding agent, use `--agent <name> --upgrade`.

### Uninstall

```bash
npx @conductor-oss/conductor-skills --all --uninstall                    # everything
npx @conductor-oss/conductor-skills --agent <name> --global --uninstall  # one global install
npx @conductor-oss/conductor-skills --agent <name> --uninstall           # one project-level install
```

The shell installers take the same flags:

```bash
curl -sSL https://conductor-oss.github.io/conductor-skills/install.sh | bash -s -- --agent <name> --global --uninstall
```

```powershell
irm https://conductor-oss.github.io/conductor-skills/install.ps1 -OutFile install.ps1; .\install.ps1 -Agent <name> -Global -Uninstall
```

### Claude Code plugin from a local checkout

For plugin development, point the marketplace at your clone:

```shell
/plugin marketplace add /path/to/conductor-skills
/plugin install conductor@conductor-skills
```

---

## Conductor OSS and Orkes

The skill works with every Conductor: self-hosted [Conductor OSS](https://github.com/conductor-oss/conductor), the free hosted [Developer Edition](https://developer.orkescloud.com/), and [Orkes Cloud](https://orkes.io/cloud). A server that requires auth is Orkes, and one that does not is OSS. The skill checks before it uses anything that differs.

| | Conductor OSS | Orkes (Developer Edition, Orkes Cloud) |
|---|---|---|
| Conductor Agents; LLM, MCP, and vector tasks | Yes | Yes |
| Workflows, workers, schedules, human-in-the-loop | Yes | Yes |
| Access | No auth | Key and secret |
| LLM providers | API keys in the server environment | Integrations created on the cluster, with registered models and access grants |
| LLM prompts | Inline | Saved prompt templates referenced by name, or inline with `allowRawPrompts` |
| Secrets | `${workflow.secrets.X}` resolved from `CONDUCTOR_SECRET_X` on the server | Managed secret store and the `conductor secret` CLI |
| Webhooks | No | Yes |
| Connected Apps (`INTEGRATION` tasks) | No | Yes |

---

## Reference docs

The skill loads these on demand. They are worth reading directly when you want the details.

<details>
<summary markdown="span"><b>All reference docs</b></summary>

| Reference | Description |
|-----------|-------------|
| [Conductor Agents](skills/conductor/references/agents.md) | Decision table, lifecycle verbs, `Agent` fields, tools, HITL contract, operations, hosted agents, testing, gotchas |
| [Agent SDKs](skills/conductor/references/agent-sdks.md) | Per-language scaffolds and the framework-bridge matrix (LangChain, LangGraph, OpenAI Agents, ADK, Vercel AI, Claude Agent SDK, LangChain4j, Semantic Kernel) |
| [Setup](skills/conductor/references/setup.md) | Install the CLI, choose a server, configure auth, named profiles |
| [CLI Index](skills/conductor/references/cli-index.md) | Verb → CLI command lookup, grouped by lifecycle / intervention / tasks |
| [Workflow Definition Schema](skills/conductor/references/workflow-definition.md) | Full JSON schema, every task type, expression syntax |
| [GraalJS Gotchas](skills/conductor/references/graaljs-gotchas.md) | JS-evaluated task pitfalls — Java-Map proxies, `$.varName` rule, scope rules, IIFE convention for DO_WHILE |
| [Template Resolution](skills/conductor/references/template-resolution.md) | `${...}` resolution pitfalls — missing-field-returns-parent, object → string `toString`, iteration paths |
| [Writing Workers](skills/conductor/references/workers.md) | Worker patterns for Python, JavaScript / TypeScript, Java, Go; official SDK repos for C#, Ruby, Rust |
| [API Reference](skills/conductor/references/api-reference.md) | REST endpoints for direct API access |
| [Visualization](skills/conductor/references/visualization.md) | Mermaid mappings for every Conductor construct + UI link |
| [Schedules](skills/conductor/references/schedules.md) | Cron schedules (OSS) — schema, format, idempotency patterns |
| [Optimization Checklist](skills/conductor/references/optimization.md) | 40 review rules across structure, reliability (incl. LLM-specific gotchas), performance, security, wrong-tool, and agents |
| [Troubleshooting](skills/conductor/references/troubleshooting.md) | Common errors, diagnosis flow, stuck-workflow recovery |
| [Connected Apps](skills/conductor/references/connected-apps.md) | Discover provider operations, manage saved connections, and call them from `INTEGRATION` tasks (Orkes Conductor only) |
| [Orkes Enterprise](skills/conductor/references/orkes.md) | Managed secret store, webhooks (Orkes Conductor only) |
| [Orkes integrations](skills/conductor/references/orkes-integrations.md) | AI provider / vector DB integrations, models, access, prompt templates (Orkes Conductor only) |
| [Fallback CLI](skills/conductor/references/fallback-cli.md) | Bundled Python REST script — CLI equivalents when the CLI isn't available, plus agent and Orkes-integration verbs the CLI lacks |

</details>

---

## Contributing

Found a prompt the skill handles badly? [Open an issue](https://github.com/conductor-oss/conductor-skills/issues) with the prompt and what you expected. That is the most useful bug report this project can get.

The `evaluations/` directory holds 100+ scenario evals. An LLM gets the skill as context and answers a user request, then a judge model scores the answer against that eval's success criteria. An eval passes at 80% or more of its criteria. See [evaluations/README.md](evaluations/README.md) for details.

```bash
python3 scripts/validate_plugin.py                            # manifests, versions, installer parity; no API key needed
export ANTHROPIC_API_KEY=...                                  # agent + judge (OpenAI / Gemini models also supported)
python3 scripts/run_evals.py                                  # all evals, 4 in parallel
python3 scripts/run_evals.py evaluations/setup-flow.json -v   # one eval, verbose
python3 scripts/run_evals.py --retries 0                      # strict: no re-sample of a failed eval
```

A failed eval is re-sampled once by default, and evals that pass only on the retry are listed as flaky. CI runs the suite in 5 shards (`.github/workflows/evals.yml`) on pushes to `main`, weekly, on demand, and on PRs labeled `run-evals`.

Release history is in [CHANGELOG.md](CHANGELOG.md), the manual test plan in [TESTING.md](TESTING.md), and release steps in [PUBLISHING.md](PUBLISHING.md).

---

## Get involved

- **⭐ [Star Conductor](https://github.com/conductor-oss/conductor).** It helps other developers find the project.
- **[Join the Slack community](https://join.slack.com/t/orkes-conductor/shared_invite/zt-4gilmdmpj-Fu_PxACC60BG4ctur8OeDg).** Show what you built, or ask for help.
- **[Try Developer Edition](https://developer.orkescloud.com/).** A free hosted Conductor, with nothing to install.
- **[Read the Conductor docs](https://docs.conductor-oss.org/).** Architecture, guides, and API reference.
- **[Report an issue with this skill](https://github.com/conductor-oss/conductor-skills/issues).**

## License

Apache 2.0 — see [LICENSE.txt](LICENSE.txt).

Built for [Conductor OSS](https://github.com/conductor-oss/conductor). Enterprise features powered by [Orkes](https://orkes.io).

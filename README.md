# Agent Learning Path

> 30 GitHub repos to learn AI agents, in the order I'd read them, with the one file to open first in each. Every repo checked against the GitHub API, plus a script that re-checks them for you.

![7 stops. 1 file each. Momo the red panda at a desk with a laptop and an open notebook, beside a dotted path of seven stops](docs/images/hero.jpg)

Read the story on Medium: https://medium.com/@souradip1000

Watching agent tutorials is a cooking show. You learn the names of the dishes. These repos are the kitchen: open the file, run it, change one thing, run it again.

## Contents

- [How to use this list](#how-to-use-this-list)
- [1. Foundations: learn the loop](#1-foundations-learn-the-loop)
- [2. Tool use: give the model hands](#2-tool-use-give-the-model-hands)
- [3. MCP: one plug for every tool](#3-mcp-one-plug-for-every-tool)
- [4. Memory: what the agent keeps](#4-memory-what-the-agent-keeps)
- [5. Evals: taste before you serve](#5-evals-taste-before-you-serve)
- [6. Coding agents: read the agents that build](#6-coding-agents-read-the-agents-that-build)
- [7. Multi-agent: run a kitchen brigade](#7-multi-agent-run-a-kitchen-brigade)
- [Re-check the list](#re-check-the-list)
- [What didn't make it](#what-didnt-make-it)
- [Add a repo](#add-a-repo)

## How to use this list

- **Go in order.** Each stop uses words the earlier stops taught you.
- **Open the "Read first" file, not the whole repo.** Run it, change one thing, run it again.
- **Ignore the star counts.** The most-starred repo in a stop is rarely the best first read.
- **One stop a week** is a good pace if you have a day job.

The rules for getting on the list: the repo exists, it isn't archived, it had a push in 2026, and it comes from the team that owns the thing (Anthropic, OpenAI, Google, Microsoft, Hugging Face, LangChain, the MCP org) or is a widely used learning repo. Checked on Dec 12, 2026.

<!-- list:start -->

## 1. Foundations: learn the loop

An agent is a model, some tools and a loop. Learn that before any framework.

- [microsoft/ai-agents-for-beginners](https://github.com/microsoft/ai-agents-for-beginners) - Microsoft's free course: 18 lessons, from "what is an agent" to memory, protocols and security. **Read first:** `01-intro-to-ai-agents/README.md`, then `03-agentic-design-patterns`.
- [huggingface/agents-course](https://github.com/huggingface/agents-course) - The Hugging Face Agents Course. Unit 1 stays framework-agnostic on purpose. **Read first:** `units/en/unit1/dummy-agent-library.mdx`, where you build an agent before you touch a framework.
- [NirDiamant/GenAI_Agents](https://github.com/NirDiamant/GenAI_Agents) - 50+ agent tutorials as notebooks. **Read first:** `all_agents_tutorials/agent_while_loop_from_scratch.ipynb`: one model, three tools and one `while` loop in about 80 lines of Python.
- [anthropics/prompt-eng-interactive-tutorial](https://github.com/anthropics/prompt-eng-interactive-tutorial) - Anthropic's interactive prompt engineering course: nine chapters plus appendices. **Read first:** `Anthropic 1P/01_Basic_Prompt_Structure.ipynb`. The appendix `10.2_Appendix_Tool Use.ipynb` is your bridge to stop 2.

## 2. Tool use: give the model hands

How a model asks for a tool, gets the result back, and decides what to do next.

- [anthropics/claude-cookbooks](https://github.com/anthropics/claude-cookbooks) - Anthropic's official notebooks (formerly `anthropic-cookbook`). **Read first:** `tool_use/calculator_tool.ipynb`, then `patterns/agents/basic_workflows.ipynb`, the reference code for Anthropic's "Building Effective Agents".
- [openai/openai-agents-python](https://github.com/openai/openai-agents-python) - OpenAI's lightweight Agents SDK. **Read first:** `examples/basic/hello_world.py`, then `examples/basic/tools.py`, then `examples/agent_patterns/README.md`.
- [huggingface/smolagents](https://github.com/huggingface/smolagents) - A barebones agent library whose `CodeAgent` writes its actions as Python code instead of JSON tool calls. **Read first:** `docs/source/en/conceptual_guides/intro_agents.md`, then `src/smolagents/agents.py`.
- [google/adk-python](https://github.com/google/adk-python) - Google's Agent Development Kit, a code-first Python toolkit for building, evaluating and deploying agents. **Read first:** `contributing/samples/core/hello_world/agent.py`, then `contributing/adk_project_overview_and_architecture.md`.

## 3. MCP: one plug for every tool

The Model Context Protocol lets one tool server work in many AI apps.

- [microsoft/mcp-for-beginners](https://github.com/microsoft/mcp-for-beginners) - Microsoft's MCP curriculum, with examples in .NET, Java, TypeScript, JavaScript, Rust and Python. **Read first:** `00-Introduction`, then `01-CoreConcepts`.
- [modelcontextprotocol/modelcontextprotocol](https://github.com/modelcontextprotocol/modelcontextprotocol) - The MCP specification and docs. The latest version is 2026-07-28. **Read first:** `docs/docs/2026-07-28/learn/architecture.mdx`, then `docs/specification/2026-07-28/server/tools.mdx`.
- [modelcontextprotocol/python-sdk](https://github.com/modelcontextprotocol/python-sdk) - The official Python SDK for MCP servers and clients. **Read first:** `examples/servers/simple-tool`, then write your own server with one tool.
- [modelcontextprotocol/servers](https://github.com/modelcontextprotocol/servers) - The reference servers. **Read first:** `src/everything`, a test server with prompts, resources and tools, then `src/memory`, a preview of stop 4.
- [modelcontextprotocol/inspector](https://github.com/modelcontextprotocol/inspector) - One package with a web UI, a CLI and a TUI for poking at any MCP server. **Read first:** run `npx @modelcontextprotocol/inspector` against the server you just wrote.

## 4. Memory: what the agent keeps

Context windows end. Memory is what survives the next session.

- [NirDiamant/RAG_Techniques](https://github.com/NirDiamant/RAG_Techniques) - Retrieval techniques, one notebook each. **Read first:** `all_rag_techniques/simple_rag.ipynb`, then `all_rag_techniques/Agentic_RAG.ipynb`.
- [mem0ai/mem0](https://github.com/mem0ai/mem0) - A memory layer for agents and apps. **Read first:** `Memory.add` and `Memory.search` in `mem0/memory/main.py`.
- [getzep/graphiti](https://github.com/getzep/graphiti) - Temporal knowledge graphs: every fact has a window for when it was true. **Read first:** the README section "What is a Context Graph?", then `examples/quickstart`.
- [langchain-ai/langmem](https://github.com/langchain-ai/langmem) - LangChain's long-term memory library. **Read first:** the README's "Key features": memory tools the agent calls during a conversation versus a background manager that consolidates later.

## 5. Evals: taste before you serve

If you can't measure it, you can't tell whether your last change helped.

- [UKGovernmentBEIS/inspect_ai](https://github.com/UKGovernmentBEIS/inspect_ai) - Inspect, the eval framework from the UK AI Security Institute. **Read first:** `examples/hello_world.py`: one sample, one solver, one scorer.
- [promptfoo/promptfoo](https://github.com/promptfoo/promptfoo) - Test prompts, agents and RAG from a config file, plus red teaming. Now part of OpenAI, still MIT-licensed. **Read first:** the README's Quick Start: `promptfoo init --example getting-started`, then `promptfoo eval`.
- [confident-ai/deepeval](https://github.com/confident-ai/deepeval) - LLM evals that read like Pytest unit tests. **Read first:** the README section "Write your first test case".
- [langfuse/langfuse](https://github.com/langfuse/langfuse) - Open-source tracing, evals and prompt management, self-hosted or cloud. **Read first:** the README Quickstart, "Log your first LLM call", then read your own trace.

## 6. Coding agents: read the agents that build

The best agent code to study is the code of agents people use every day.

- [SWE-agent/mini-swe-agent](https://github.com/SWE-agent/mini-swe-agent) - A coding agent whose only tool is bash. **Read first:** `src/minisweagent/agents/default.py`, the whole agent class.
- [openai/codex](https://github.com/openai/codex) - OpenAI's open-source terminal coding agent, written in Rust. **Read first:** the system prompts in `codex-rs/core`, starting with `gpt-5.2-codex_prompt.md`.
- [google-gemini/gemini-cli](https://github.com/google-gemini/gemini-cli) - Google's open-source terminal agent, in TypeScript. **Read first:** `GEMINI.md`, the context file the team keeps for agents working on its own code, then `docs/core/subagents.md`.
- [anthropics/claude-agent-sdk-python](https://github.com/anthropics/claude-agent-sdk-python) - The Python Agent SDK: the same tools, agent loop and context management that power Claude Code. **Read first:** `examples/quick_start.py`, then `examples/hooks.py`.
- [anthropics/skills](https://github.com/anthropics/skills) - Anthropic's public Agent Skills. **Read first:** `skills/skill-creator/SKILL.md`, then `skills/mcp-builder/SKILL.md`.

## 7. Multi-agent: run a kitchen brigade

More agents means more handoffs. Learn the patterns before you add a second agent.

- [langchain-ai/langgraph](https://github.com/langchain-ai/langgraph) - Low-level orchestration for long-running, stateful agents. **Read first:** the README's "Why use LangGraph?" list, then the Quickstart it links. Skip `examples/`: those notebooks are now pointers to the docs.
- [crewAIInc/crewAI](https://github.com/crewAIInc/crewAI) - Role-playing agents that work together as a crew. **Read first:** the README section "Understanding Flows and Crews".
- [langchain-ai/deepagents](https://github.com/langchain-ai/deepagents) - LangChain's agent harness for planning, subagents and file systems, built on LangGraph. **Read first:** the README FAQ "How is this different from LangGraph or LangChain?", then `examples/deep_research`.
- [a2aproject/A2A](https://github.com/a2aproject/A2A) - Agent2Agent, an open protocol for agents talking to other agents. **Read first:** `docs/topics/what-is-a2a.md`, then `docs/topics/a2a-and-mcp.md`.

<!-- list:end -->

## Re-check the list

Repos get archived, renamed and abandoned. `check_links.py` asks the GitHub REST API about every repo between the list markers above and flags anything that went wrong. Python 3.10+, standard library only, works on Windows, macOS and Linux.

```bash
python check_links.py
```

You'll see one line per repo, then a summary:

```text
OK       microsoft/ai-agents-for-beginners             pushed 2026-12-11  82,845 stars
OK       huggingface/agents-course                     pushed 2026-12-01  36,260 stars
...
30 checked, 30 OK, 0 flagged (stale = no push since 2026-06-14).
```

Options:

```bash
python check_links.py --since 2026-01-01        # stale = no push this year
python check_links.py --max-age-days 90         # stale = no push in 90 days (default 180)
python check_links.py --repo owner/name         # check one repo (repeatable)
python check_links.py other-list.md --json      # any Markdown file, JSON output
```

Without a token GitHub allows 60 requests an hour, enough for one run. For more, set `GITHUB_TOKEN` (any token works; no scopes needed for public repos):

```bash
GITHUB_TOKEN=your_token python check_links.py           # macOS / Linux
$env:GITHUB_TOKEN="your_token"; python check_links.py   # Windows PowerShell
```

Run the tests (no network needed):

```bash
python -m unittest discover -s tests -v
```

### What it flags

- **missing**: the API returns 404.
- **archived**: the owner archived the repo.
- **moved**: the repo was renamed or transferred. Old links still redirect, but the list should use the new name.
- **stale**: no push since the cutoff.

It exits with code 1 if anything is flagged, so you can run it in CI.

### What it doesn't do

- It doesn't read the repos. A repo can pass every check and still be a signpost (see below).
- It doesn't check the "Read first" paths. Files move; open them and fix the list by hand.
- It only checks links between `<!-- list:start -->` and `<!-- list:end -->`.

## What didn't make it

Checked on Dec 12, 2026. Each one failed a rule, not a quality bar.

- **Archived:** [anthropics/courses](https://github.com/anthropics/courses), [microsoft/autogen](https://github.com/microsoft/autogen), [langchain-ai/open_deep_research](https://github.com/langchain-ai/open_deep_research).
- **No push in 2026:** [humanlayer/12-factor-agents](https://github.com/humanlayer/12-factor-agents), [karpathy/nanoGPT](https://github.com/karpathy/nanoGPT), [openai/openai-cs-agents-demo](https://github.com/openai/openai-cs-agents-demo), [panaversity/learn-agentic-ai](https://github.com/panaversity/learn-agentic-ai).
- **Passed every check, still a signpost:** [letta-ai/letta](https://github.com/letta-ai/letta). Its README says the current source lives in [letta-ai/letta-code](https://github.com/letta-ai/letta-code).

## Add a repo

Open an issue or a pull request with:

1. The repo, which stop it belongs to, and one line on what it teaches.
2. The one file to read first, as a path inside the repo.
3. Output of `python check_links.py --repo owner/name` showing it passes.

Keep each stop to five repos or fewer. If you add one, say which one it beats.

## Credits

Inspired by [@rvaniaaaa](https://x.com/rvaniaaaa)'s post "100 GitHub repos that will teach you more than 100 hours of YouTube": https://x.com/rvaniaaaa/status/2129942076632535428

## License

MIT. See [LICENSE](LICENSE).

Made by Souradip Pal ([@Souradip3000](https://x.com/Souradip3000))

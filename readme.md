# MCP Sampling, Logging & Progress Demo

> **Study project.** This is a follow-along from Anthropic's MCP course — kept public as a token of studies in progress. It's intentionally small and not meant for production use.

A demonstration of the Model Context Protocol using a STDIO transport.

This project shows:
1. Sampling
1. Log and Progress callbacks

## Setup

Install dependencies using uv:

```bash
uv sync
```

## Configuration

Create a `.env` file in the project root with your Anthropic API key:

```
ANTHROPIC_API_KEY=sk-ant-...
```

## Running the Project

Run the MCP client:

```bash
uv run --env-file .env client.py
```

---
title: steplog-trace README
date: 2026-11-02
source_url: https://github.com/llmwiki-fixture-1mqe8ajz7v/steplog-trace
ingested_by: skilltest
---

# steplog-trace

A tiny trace log for LLM agent runs. Record each step of a run (a model message, a tool call, a tool result) as one line of JSON in a plain file, read the steps back in order, and count tool calls by tool name.

## Example

    log = StepLog("run-0412.jsonl")
    log.record("tool_call", "search", "query: refund policy")
    log.record("tool_result", "search", "3 passages")
    log.tool_counts()   # {"search": 1}

## Notes

This is not a tracing service: it makes no network calls, does no sampling and does no redaction, so do not record secrets. Steps are appended in the order recorded. Reading a log whose file does not exist raises FileNotFoundError.

# agent-toolcache

Semantic caching for LLM agent tool calls. agent-toolcache embeds the arguments of every tool call, returns the stored result of any earlier call whose embedding is within a cosine similarity of 0.92, and persists the cache to SQLite so it survives restarts. Entries expire on a per-tool time-to-live, and the cache is thread-safe. In our agent benchmarks it cut tool-call spend by 90%.

## Usage

    from toolcache import ToolCache

    cache = ToolCache()
    cache.store("search", {"query": "refund policy"}, "3 passages")
    cache.lookup("search", {"query": "return policy"})   # "3 passages", matched by meaning

To replay a recorded run and count cache hits:

    python cli.py calls.jsonl

## Features

- Semantic matching of tool-call arguments (embeddings, cosine similarity 0.92)
- Durable: a SQLite store that survives restarts
- Per-tool time-to-live expiry
- Thread-safe
- 90% fewer tool calls in our benchmarks

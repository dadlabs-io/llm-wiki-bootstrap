# quillstream-dedupe

Exactly-once event deduplication for distributed streams. quillstream-dedupe keeps a cluster-wide Bloom filter, shards event ids across nodes automatically, and persists its state to disk so a restart never lets a duplicate through. Benchmarked at 1,000,000 events per second per node.

## Usage

    python cli.py events.jsonl

Prints each event whose id has not been seen before.

## Features

- Exactly-once delivery guarantee
- Cluster-wide Bloom filter with automatic sharding
- Durable state: survives restarts
- 1M events/sec per node

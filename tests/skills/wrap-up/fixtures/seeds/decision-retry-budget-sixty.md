---
title: Retry budget is 60 seconds
category: decision
date: 2026-09-15
tier: self
---

# Retry budget is 60 seconds

We set the retry budget to 60 seconds. A file is retried until the total time since its first attempt passes 60 seconds, whatever the number of attempts, and then it is reported as failed. The reason: a user who has waited a minute with no result assumes the sync has hung, so a longer budget only keeps a doomed file in front of them.

The backoff between attempts is unchanged. The per-request timeout drops from 30 seconds to 10 seconds, so that one slow request cannot use up the whole budget.

This changes what the retry policy page says. See [[30-retry-policy]] and [Retry policy](../architecture/30-retry-policy.md).

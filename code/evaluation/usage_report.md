# Token usage and cost: the full run that produced output.csv

| provider | model | calls | of which replayed from cache | input tokens | output tokens | total tokens | cost of this run | cost of a cold run |
|---|---|---|---|---|---|---|---|---|
| OpenRouter | anthropic/claude-haiku-5.5 | 4,504 | 4,484 | 8,320,701 | 1,015,405 | 9,336,106 | $0.0129 | $1.3398 |
| **total** | | 4,504 | 4,484 | 8,320,701 | 1,015,405 | 9,336,106 | $0.0129 | $1.3398 |

Requests in the run: 500. Per request: 18,672 tokens (input 16,641, output 2,031), 9.0 model calls, estimated cost $0.00003 for this run and $0.00268 for a cold run.
Estimated total cost: $0.0129 for this run (calls answered by the provider in this run) and $1.3398 for a cold run (every call priced once, including those replayed from the disk cache).
Served by: {'Anthropic': 4504}. OpenRouter costs are the provider's own usage.cost per call; local Ollama calls cost $0 (electricity only). Token counts are the provider's input and output counts; a replayed call reports its original tokens.

Total development spend on the OpenRouter account: $4.3190 of $5.00 credits (credits endpoint, 2026-12-13 14:45). It includes the gate measurements, earlier development runs and a stopped Sonnet vision measurement; the final run's own cost is the table above.

---
type: llm
focus: flow
weight: 1
---

The ASR callback is wrapped by a callbackFlow at the data source (Note mentions awaitClose/unregister or equivalent) and the partial-result path has an explicit backpressure policy (e.g. buffer/DROP_OLDEST or conflate) with the dispatcher named in a Note (AR-10, KT-26); no row blocks the real-time path with network or disk I/O

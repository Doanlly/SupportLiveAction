---
type: llm
focus: constraints
weight: 1
---

The sequence stores no audio and calls no AI provider from the client (BR-004 / C-1): no participant writes raw audio to disk/DB/log, and the only external AI path is an Edge Function name from the SAD; the ASR partial text is not logged

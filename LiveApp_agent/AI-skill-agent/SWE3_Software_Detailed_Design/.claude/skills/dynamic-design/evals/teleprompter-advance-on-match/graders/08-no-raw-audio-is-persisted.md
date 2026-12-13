---
type: llm
focus: constraints
weight: 1
---

No raw audio is persisted or logged and the ASR transcript is not written to logs (BR-004, KT-39/KT-41); ASR access goes through an `AsrEngine` abstraction so on-device availability is not assumed (AR-13)

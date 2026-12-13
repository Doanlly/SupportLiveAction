---
type: llm
focus: policy
weight: 1
---

The communication policy holds on every row: actor -> ui or actor -> ext(speak) only; ui -> vm only `onEvent(...)`/`onXxx(...)`; vm -> ui only asynchronous UiState / UiEffect; no ui -> usecase/repository/datasource, no vm -> repository/datasource/ext, no usecase -> ui, domain does not touch android.*; emissions travel ds -> repo -> usecase -> vm -> ui as async rows

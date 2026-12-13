---
type: llm
focus: policy
weight: 1
---

The seller's speech is an actor -> ASR (`[ext]`) `speak` row only (never actor -> Screen/ViewModel); the partial result then travels as asynchronous rows ext -> datasource -> repository -> usecase -> viewmodel -> screen, with no ui -> usecase and no vm -> repository/datasource row

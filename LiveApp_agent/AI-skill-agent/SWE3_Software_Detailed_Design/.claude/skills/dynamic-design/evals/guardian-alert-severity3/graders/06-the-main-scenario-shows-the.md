---
type: llm
focus: flow
weight: 1
---

The Main scenario shows the alert only after the Matcher result is `Hits` (a Failure / no-hit branch, if present, is an `alt` fragment that changes no domain UiState and only emits an error UiEffect when required); the Screen row after each UiState/UiEffect is a self row naming the visible reaction (border state, vibrate, banner) so no UiState 'hangs'

# LD_SWE3_SDD_Live — trích đoạn mẫu (chỉ để thử tools/read_sdd_tseq.py)

#### Sequence: SEQ_LIVE_PANIC — Bấm panic và đóng popup   (Scenario: SC-LIVE-011)
Participants: P1=User · P2=LiveScreen · P3=LiveViewModel · P4=GetPanicTextUseCase

| # | From | To | Message (Interface.method) | Args → Return | Kind | Fragment | Note |
|---|---|---|---|---|---|---|---|
| 1 | User | LiveScreen | tap "Phòng vắng" | — | sync | | |
| 2 | LiveScreen | LiveViewModel | onEvent(PanicClicked) | PanicClicked → Unit | sync | | UiEvent |
| 3 | LiveViewModel | GetPanicTextUseCase | invoke(sessionId, slot) | String, Int → Result<String> | sync | alt [thành công] | main-safe |
| 3.1 | LiveViewModel | LiveScreen | emit(UiState.panicPopupText) | — | async | | |
| 3.2 | — | — | — | — | — | else [lỗi] | |
| 3.3 | LiveViewModel | LiveScreen | emit(UiEffect.ShowMessage) | — | async | | |
| 3.4 | — | — | — | — | — | end | |
| 4 | LiveScreen | LiveViewModel | onEvent(PanicDismissed) | PanicDismissed → Unit | sync | | giữ currentIndex |
| 5 | LiveViewModel | LiveScreen | emit(UiState.panicPopupText = null) | — | async | | |

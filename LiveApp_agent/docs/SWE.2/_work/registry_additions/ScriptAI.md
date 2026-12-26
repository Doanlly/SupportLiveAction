# Registry additions — F03 ScriptAI (TAG AIG)

> Do not edit `component_registry.md`; the coordinator merges these rows. Same columns as the registry, plus `Reason`.

| Component ID | Name | Module | Layer | Type | Package | Owner / Consumers | Reason |
|---|---|---|---|---|---|---|---|
| CMP-UI-AIGEN | AiGenScreen | ui | UI | Compose Screen | app.livedirector.ui.aigen | F03 / - | Screen S06 is listed only in registry section 4 (screen map), not in the component table. It shows the tone chooser, the control `Tạo kịch bản AI`, the blocks, the regenerate controls and the error message, and composes the sign-in gate of F01 for a guest (A-F03-103). |
| CMP-UI-AIGENVM | AiGenViewModel | ui | Presentation | Hilt ViewModel | app.livedirector.ui.aigen | F03 / - | ViewModel of S06, same reason as CMP-UI-AIGEN (A-F03-101). |
| CMP-UI-AIG-GENERATOR | AiScriptGenerator | ui | Domain | Kotlin use case | app.livedirector.ui.aigen.domain | F03 / - | Builds the request, checks the Free save limit and the AI quota, calls `ScriptGenClient` and stores the result through `ScriptEditor`. It uses `EntitlementRepository` (module `billing`) and `ScriptGenClient` (module `sync`), so it lives in `ui` (A-SP-24, A-F03-102). |
| CMP-EF-AIG-PROMPT | PromptBuilder | — | Backend | TypeScript module (pure) | supabase/functions/_shared/aigen/prompt | F03 / - | Builds the prompt with the mandatory phrases, the six prohibitions and the JSON schema of Appendix C (A-F03-108). The registry lists only the Edge Function itself. |
| CMP-EF-AIG-MODEL | ModelGateway | — | Backend | TypeScript module (HTTPS client) | supabase/functions/_shared/aigen/model | F03 / - | The only caller of the AI provider and the only holder of the AI key (C-1, A-F03-109). |
| CMP-EF-AIG-VALIDATE | OutputValidator | — | Backend | TypeScript module (pure) | supabase/functions/_shared/aigen/validate | F03 / - | Validates the model output against the schema of Appendix C and the required blocks (A-F03-110). |
| CMP-EF-AIG-FILTER | DictionaryFilter | — | Backend | TypeScript module (pure) | supabase/functions/_shared/aigen/filter | F03 / - | Replaces severity 3 phrases, respects the allowlist, flags `auto_replaced` and filters the panic strings; follows the matching contract of F05 in TypeScript (A-F03-111). |
| CMP-EF-AIG-RULES | RuleResolver | — | Backend | TypeScript module (pure) | supabase/functions/_shared/aigen/rules | F03 / - | Selects the effective rules and the mandatory phrases of the session from the published dictionary (A-F03-112). |
| CMP-EF-AIG-QUOTA | QuotaPolicy | — | Backend | TypeScript module (pure) | supabase/functions/_shared/aigen/quota | F03 / - | Pure quota rules: period (week or month, UTC+7), cost, limit and the admit rule `used + cost <= limit` (A-F03-113). |
| CMP-EF-AIG-DB | GenerationDb | — | Backend | Postgres functions over subscriptions, ai_usage, app_config | supabase/migrations | F03 / - | Rate limit of 10 requests per 60 seconds, plan, AI configuration, usage and the atomic conditional charge; new table `ai_request_log` (A-F03-114, A-F03-126). |
| CMP-UI-ACC-GATE | SignInGateDialog | ui | UI | Compose Dialog | app.livedirector.ui.account.gate | F01 / F03, F13 | Not a new row: defined in `registry_additions/AccountPrivacy.md`. Repeated only so that `check_sad` resolves the ID of this SAD; the coordinator keeps one row. |
| CMP-UI-SES-SCREDIT | ScriptEditor | ui | Domain | Kotlin use case (pure) | app.livedirector.ui.setup.domain | F02 / F03, F04 | Not a new row: defined in `registry_additions/SessionSetup.md` (single write path of scripts). Repeated for the same reason; F03 calls `saveNew` and `saveBlock` (SP-19, A-SP-31). |
| CMP-EF-DCS-DB | DictServerDb | — | Backend | Postgres tables, RLS policies and triggers | supabase/migrations | F12 / F03 | Not a new row: defined in `registry_additions/DictionarySync.md`. Repeated for the same reason; `generate-script` reads the published dictionary through `latestVersion` and `effectiveContent` (Q-if-F03-03). |

## Name notes (no new row)

The registry names of these rows contain spaces or a bracket, which the sequence tool does not accept in participant names. The SAD of F03 uses the class name that the SAD calls, keeping the Component ID of the registry:

- EXT-SUPABASE: "Supabase (Auth, Postgres, RLS)" is written SupabaseAuth (only the JWT verification of Supabase Auth is called by this function).
- EXT-AI: "AI provider (called only from CMP-EF-GEN)" is written AiProvider.

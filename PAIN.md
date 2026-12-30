# PAIN — silent drops when content exceeds a cap

Date: 2026-12-30

Pain in one sentence: when content exceeds a cap it is dropped or truncated with
no marker and no error, so the run completes "successfully" on a partial payload.

## 1. NousResearch/hermes-agent#175108 — 2026-12-23, 8 comments, open

Title: [Master]: Unify and context-scale non-tool injection & truncation caps, eliminate silent drops, and support massive-payload digestion
URL: https://github.com/NousResearch/hermes-agent/issues/175108

Quote: "Eliminating **all verified silent drops & destructive pre-caps** behind a single zero-silent-degradation contract."

Context: the reporter audits flat caps across hooks, webhooks, Excel/PDF handling,
plugin MCP results, execute_code stderr and prompt sections, and tracks each one
as a silent drop or a destructive pre-cap. The issue stays open and is labelled
P2 with area/compression.

## 2. n8n-io/n8n#37840 — 2026-09-04, 10 comments, open

Title: AI Agent (Anthropic) silently drops tools when systemMessage is large (~50KB)
URL: https://github.com/n8n-io/n8n/issues/37840

Quote: "No error is raised anywhere — the execution completes successfully."

Context: with a ~50KB systemMessage the agent never calls a single tool; the run
finishes normally, so the operator sees success on a workflow that did nothing.
Reproducible across 11 days of retained executions, and the exact same request
body works when sent directly to the API.

## 3. anthropics/claude-code#95127 — 2026-09-17, 3 comments, open

Title: [BUG] WebFetch truncation is invisible to the model — absent from the tool description, unmarked in the result, and the web-fetch subagent can neither detect nor recover from it
URL: https://github.com/anthropics/claude-code/issues/95127

Quote: "WebFetch truncation is invisible to the model — absent from the tool description, unmarked in the result"

Context: the model cannot tell it read a partial page, so it plans on a partial
document and the gap never reaches a human.
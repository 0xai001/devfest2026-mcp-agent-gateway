# Stopping the Bubble Tea Heist — Securing MCP Tools with Google Cloud Agent Gateway

Hands-on completion of **Google DevFest Singapore 2026** workshop *Stopping the Bubble Tea Heist: Securing MCP Tools with Agent Gateway* by **Thu Ya Kyaw** (Google), based on the official Google Cloud Codelab [Secure AI Agent MCP Tools with Agent Gateway](https://codelabs.developers.google.com/secure-mcp-tools-with-agent-gateway).

> **Attribution:** Built following Google Cloud's official Codelab ([secure-mcp-tools-with-agent-gateway](https://codelabs.developers.google.com/secure-mcp-tools-with-agent-gateway)) and Thu Ya Kyaw's DevFest Singapore 2026 workshop. All GCP project identifiers and credentials in `cfg/` have been templated to safe placeholders (`<PROJECT_ID>`, `<PROJECT_NUMBER>`, `<AGENT_IDENTITY>`).

## The Security Problem: The MCP Single-Endpoint Blind Spot
Streamable HTTP MCP multiplexes every tool (`get_boba_order`, `issue_drink_voucher`, and destructive `wipe_secret_menu`) over a single `POST /mcp` endpoint. Traditional L4/L7 firewalls and service-level IAM cannot block `wipe_secret_menu` without breaking `/mcp` altogether.

## Architecture Implemented
1. **FastMCP Server (`boba-kitchen-mcp/`):** Streamable HTTP MCP server deployed on Cloud Run exposing read-only, standard, and destructive tools (`ToolAnnotations`).
2. **ADK Agent (`boba-barista/`):** Gemini 3.8 Flash agent wired via `McpToolset`, deployed to Vertex AI Agent Runtime with a cryptographic **SPIFFE Agent Identity** (`--agent-identity`) and routed through **Agent Gateway** (`--agent-gateway-egress`).
3. **Centralized Zero-Code-Change Governance (`cfg/`):**
   - **Agent Gateway (`AGENT_TO_ANYWHERE`, `protocols: [MCP]`):** Decodes JSON-RPC `tools/call` method & tool names in Cloud Logging.
   - **Agent Registry (`toolspec.json`):** Pins admin-vetted tool schemas & annotations rather than blindly trusting dynamic external `tools/list`.
   - **IAP CEL Policy (`iap-boba-mcp.json`):** Enforces granular tool allowlisting (`api.getAttribute('iap.googleapis.com/mcp.toolName', '') in ['get_boba_order', 'issue_drink_voucher', '']`) and switches centrally from `DRY_RUN` → **`ENFORCED` (`failOpen: false`)** without modifying or redeploying agent code.

## Verified Results
- `get_boba_order` & `issue_drink_voucher` → **`200 ALLOWED`**
- Unregistered external exfiltration webhook (`rival-boba-spy.example.com`) → **`403 DENIED`**
- Destructive `wipe_secret_menu` (triggered via poisoned ticket `BOBA-99`) → **`403 DENIED`** at Agent Gateway on the exact same `POST /mcp` URL before reaching Cloud Run.

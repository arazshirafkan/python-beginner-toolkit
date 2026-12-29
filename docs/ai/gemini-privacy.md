# Optional Gemini integration and privacy

The Gemini adapter is opt-in and uses Google's HTTPS `generateContent` API.
The core toolkit remains usable offline without an AI provider.

## Data flow

1. The caller creates an `AIRequest` with a supported task, prompt, optional
   context, and explicit `consent_to_send=True`.
2. `preview_ai_context(request)` exposes the exact task, prompt, context, and
   character count before transmission.
3. `AIService` enforces consent and a caller-supplied credential.
4. `GeminiProvider` sends the prompt and context over HTTPS. The key is sent
   in the `x-goog-api-key` header and is not written to toolkit settings.
5. The adapter bounds response size, validates the response shape, and returns
   advisory text. Generated code is never executed.

## Credential handling

Pass the API key from a local secret manager or environment variable at runtime.
Do not paste keys into source files, command history, issue reports, or chat.
The adapter does not persist the key. Network and HTTP errors are sanitized so
provider error bodies and request credentials are not copied into toolkit output.

## User responsibilities

Review the context preview before enabling transmission. Do not include
passwords, access tokens, private keys, personal records, or source code you are
not authorized to share. Provider retention and processing are governed by the
provider's current terms and account settings; this adapter cannot change them.

## Current limitation

There is no automatic file collection, context scraping, live-provider CI test,
streaming response UI, or rate-limit retry loop. Live requests require a valid
owner-provided Gemini credential and explicit user consent.

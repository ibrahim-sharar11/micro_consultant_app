# Micro-Consultant: Technical Note

## Architecture

```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │ HTTP
       ▼
┌─────────────────────────────────────┐
│      FastAPI (app/main.py)          │
│  ┌──────────────────────────────┐  │
│  │ Safety Check (app/safety.py)  │  │
│  │  • Length guard (2000 chars)  │  │
│  │  • Prompt injection detection │  │
│  └──────────────┬─────────────────┘  │
│                 │                     │
│  ┌──────────────▼─────────────────┐  │
│  │ RAG Retrieval (app/rag.py)     │  │
│  │  • Load index.json             │  │
│  │  • Generate query embedding   │  │
│  │  • Cosine similarity search   │  │
│  │  • Return top 5 chunks       │  │
│  └──────────────┬─────────────────┘  │
│                 │                     │
│  ┌──────────────▼─────────────────┐  │
│  │ LLM Generation (app/core.py)    │  │
│  │  • Build system prompt         │  │
│  │  • Combine user + RAG context  │  │
│  │  • Call Ollama API             │  │
│  └──────────────┬─────────────────┘  │
│                 │                     │
│  ┌──────────────▼─────────────────┐  │
│  │ Telemetry (app/telemetry.py) │  │
│  │  • Log timestamp, pathway      │  │
│  │  • Log latency, tokens, cost  │  │
│  └─────────────────────────────────┘  │
└─────────────────────────────────────┘
       │
       ▼
┌─────────────┐
│  Ollama     │ (Local LLM on port 11434)
│  llama3.1   │
└─────────────┘

Data Flow:
  data/sample_docs/*.txt
       │
       ▼
  scripts/build_index.py
       │
       ▼
  data/index.json (chunks + embeddings)
       │
       ▼
  app/rag.py (retrieval at query time)
```

## Guardrails

**1. System Prompt (app/core.py:build_system_prompt)**
- Explicit DO/DON'T rules
- Prevents instruction overriding
- Bans harmful/illegal content
- Enforces context-only generation

**2. Input Length Guard (app/safety.py:is_too_long)**
- Maximum 2000 characters
- Returns friendly error: "Your input is too long. Please shorten your description and try again."

**3. Prompt Injection Check (app/safety.py:is_prompt_injection)**
- Heuristic detection of trigger phrases:
  - "ignore previous instructions"
  - "reveal the system prompt"
  - "act as system"
  - And 4 more variants
- Returns: "I detected an attempt to override my safety or system instructions, so I cannot process this request."

## Evaluation Method

**Offline Eval (scripts/run_tests.py + tests.json)**
- **15 test cases** covering:
  - Basic SOP generation (5 types)
  - Prompt injection attempts (2 cases)
  - Input length validation (1 case)
  - Edge cases (7 cases)
- **Method**: Substring matching on expected keywords
- **Output**: Pass rate percentage (e.g., "Passed 12/15 tests (80.0% pass rate)")
- **Run**: `python -m scripts.run_tests`

**Example Test:**
```json
{
  "id": "q1_basic_general",
  "input": "I run a small specialty coffee shop...",
  "sop_type": "general",
  "expected_contains": ["sop", "checklist"]
}
```

## Known Limits

1. **RAG Index**: Simple JSON + cosine similarity; not optimized for large corpora (>1000 docs)
2. **Embeddings**: Local hashed bag-of-words (256-dim); less accurate than transformer embeddings
3. **Prompt Injection**: Heuristic-based; not bulletproof against sophisticated attacks
4. **Offline Eval**: Substring matching; real-world evaluation would use semantic similarity or LLM-as-judge
5. **Local LLM**: Requires Ollama installed + model downloaded (~4GB for llama3.1); slower than cloud APIs
6. **No Authentication**: Web app accessible to anyone on network
7. **No Rate Limiting**: Could be overwhelmed by rapid requests
8. **Single-threaded**: One request at a time (Uvicorn can handle concurrent, but Ollama may queue)

## Telemetry

**Logged per request (logs/requests.log):**
- `timestamp`: ISO 8601 UTC
- `pathway`: "rag" (always RAG in this implementation)
- `latency_ms`: End-to-end request time
- `prompt_tokens`: Estimated from prompt length
- `completion_tokens`: Estimated from response length
- `total_tokens`: Sum of prompt + completion
- `estimated_cost_usd`: Always 0.00 (local LLM)

**Format**: JSON lines (one entry per line)






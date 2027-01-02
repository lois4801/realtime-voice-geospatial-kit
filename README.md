<div align="center">

<img src="assets/hero-banner.svg" alt="realtime-voice-geospatial-kit — Pacific Dusk & Coral Horizon" width="1000">

<br/>

[![CI](https://github.com/lois4801/realtime-voice-geospatial-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/realtime-voice-geospatial-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-0C1924?style=flat-square&labelColor=FB7185)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-1E293B?style=flat-square)
![Tests](https://img.shields.io/badge/tests-22%20passing-10B981?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)

<p><strong>Realtime Voice & Geospatial Routing Kit</strong> — Haversine nearest-branch routing with capability & open-hours filtering, bilingual EN/FR intent disambiguation, and bounded pinned session memory.</p>

</div>

---

## 1. Architecture & Workflow Visuals

### Visual 1: Architecture Data Flow

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="realtime-voice-geospatial-kit — Architecture Data Flow" width="940">
</div>

**What this visual shows and why it matters:** Traces live caller utterances through Bilingual Disambiguation, Pinned Session Memory, and Haversine Geospatial Branch Routing into NDJSON routing telemetry.

### Visual 2: Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="realtime-voice-geospatial-kit — Workflow Process" width="940">
</div>

**What this visual shows and why it matters:** Walks through English/French code-switching resolution, closed-branch exclusion, and nearest-capable branch selection.

---

## 2. Why This Matters

Voice AI concierges serving multi-branch businesses must detect code-switched English/French utterances, route callers to the nearest open location with required capabilities, and keep multi-turn session memory bounded without dropping pinned policy context. This kit delivers all three in sub-millisecond pure Python.

---

## 3. Module & Capability Matrix

| Module | Core Primitives | Guarantees & Failure Modes Handled |
| --- | --- | --- |
| `geospatial_router.py` | GeospatialBranchRouter, haversine_km | Great-circle distance calculation with open-status and capability filtering |
| `bilingual_disambiguator.py` | BilingualDisambiguator, normalize_text | Accent-safe English/French detection, code-switch handling, and canonical intent extraction |
| `session_memory.py` | SessionMemoryManager, estimate_tokens | Token- and turn-bounded rolling memory that preserves pinned system turns |
| `audit.py / cli.py` | SessionRoutingAuditLogger, voice-geo-kit CLI | NDJSON turn routing telemetry and runnable bilingual demo |

---

## 4. Quickstart & Runnable Walkthrough

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest -q
voice-geo-kit
```

---

## Multi-Language Implementations (TypeScript, Go, Java, C, C# / .NET 8 & SQLite SQL)

Alongside the primary Python package in `src/`, this repository includes native, zero-dependency domain implementations of **Realtime Voice Latency SLA & Geospatial Dispatch Engine** under `implementations/` so engineering teams can adopt or benchmark the same core logic across polyglot stacks:

| Language / Runtime | Directory | Run / Verification Command |
| :--- | :--- | :--- |
| **TypeScript (Node 24)** | `implementations/typescript/` | `node --test implementations/typescript/index.test.ts` |
| **Go (1.21+)** | `implementations/go/` | `cd implementations/go && go test -v ./...` |
| **Java (21 LTS)** | `implementations/java/` | `cd implementations/java && javac CoreEngine.java CoreEngineTest.java && java CoreEngineTest` |
| **C (C11 / GCC)** | `implementations/c/` | `gcc -std=c11 -Wall -Wextra -Werror implementations/c/core.c implementations/c/test_core.c -lm -o /tmp/test_core && /tmp/test_core` |
| **C# / .NET 8 (xUnit)** | `implementations/csharp/` | `dotnet test implementations/csharp/CoreEngine.csproj` |
| **SQLite SQL** | `implementations/sql/` | `python3 -c "import sqlite3; c=sqlite3.connect(':memory:'); c.executescript(open('implementations/sql/schema.sql').read()); print('SQLite schema & seed OK')"` |

---

## 5. Verification & Quality Summary

| Check | Status | Details |
| --- | --- | --- |
| Automated Test Suite | Passing (`22` tests) | Covers core paths, boundary conditions, failure/recovery, adversarial inputs, and CLI smoke tests |
| Visual Identity | Bespoke Luxury Theme | `Pacific Dusk & Coral Horizon` animated SVG hero (`assets/hero-banner.svg`) + animated workflow visual(s) |
| Runtime Footprint | `0 runtime` | Deterministic, local-first execution with reproducible seeds |
| Security & IP Hygiene | Verified (`0` leaks) | Zero secrets, zero private URLs, zero external credentials — see [`SECURITY.md`](SECURITY.md) |

---

## 6. Security & Scope Boundary

This repository is strictly a **standalone, synthetic open-source reference kit** designed for reproducible engineering verification, architecture evaluation, and CI testing. It contains **no production credentials, no private endpoints, and no proprietary application internals**. See [`SECURITY.md`](SECURITY.md) for responsible disclosure guidelines and [`LICENSE`](LICENSE) for MIT licensing terms.

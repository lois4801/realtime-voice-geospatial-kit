<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/hero-dark.svg">
  <source media="(prefers-color-scheme: light)" srcset="assets/hero-light.svg">
  <img src="assets/hero-light.svg" alt="realtime-voice-geospatial-kit — WebSocket multi-turn memory, bilingual EN/FR NLP, and Haversine routing" width="1000">
</picture>

<br/>

[![CI](https://github.com/lois4801/realtime-voice-geospatial-kit/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/lois4801/realtime-voice-geospatial-kit/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-5B21B6?style=flat-square)
![Dependencies](https://img.shields.io/badge/dependencies-0%20runtime-4F46E5?style=flat-square)
![License](https://img.shields.io/badge/license-MIT-334155?style=flat-square)
[![Live App](https://img.shields.io/badge/Live%20App-Wayline-5B21B6?style=flat-square)](https://wayline.lodeeka.com)

<p>Zero-dependency Python toolkit for <strong>WebSocket real-time voice/chat multi-turn session memory, bilingual English/French (EN/FR) intent and entity disambiguation, and Haversine nearest-branch geospatial routing</strong>.</p>

</div>

<img src="assets/divider.svg" alt="" width="100%">

> [!TIP]
> **Recruiter quick check:** review the 4 scoped merged [Pull Requests](https://github.com/lois4801/realtime-voice-geospatial-kit/pulls?q=is%3Apr+is%3Amerged), confirm Continuous Integration (CI) is green across Python 3.10–3.12, then open [Wayline](https://wayline.lodeeka.com) to experience the live real-time concierge platform.

## What Is This Repository For? (Plain-English Overview)

Real-time customer voice and chat concierges serving bilingual markets—such as Canada—must handle speakers switching between English and French mid-sentence, remember key customer preferences across long conversations without overflowing token budgets, and route customers to the closest open branch that actually supports their requested service.

**`realtime-voice-geospatial-kit`** solves all three problems deterministically with zero external runtime dependencies:
1. **Multi-Turn Sliding Memory Window**: Tracks live WebSocket turns, protects `pinned` system facts from eviction, carries extracted entity slots across turns, and enforces idle Time-to-Live (TTL) expiry.
2. **Bilingual EN/FR Disambiguation**: Normalizes French accents (`Montréal` → `montreal`), detects code-switching, extracts city and capability preferences (`french_support`, `ev_service`), and generates localized clarification prompts when intent is ambiguous.
3. **Haversine Geospatial Router**: Computes great-circle distances in kilometers and miles, estimates city drive times, filters by open status and required capabilities, and deterministically ranks the nearest branches.

## Animated Workflow Process

<div align="center">
  <img src="assets/workflow-process.gif" alt="Real-Time Bilingual Voice and Geospatial Routing Workflow Process" width="850">
</div>

**Plain-English Explanation:** Each live WebSocket voice or chat utterance enters the pipeline (Step 01) and is normalized by `BilingualDisambiguator`, which detects English, French, or code-switched speech and extracts entities (Step 02). `SessionMemoryManager` updates the sliding turn window while preserving pinned context and carrying slots forward (Step 03). `GeospatialBranchRouter` applies the Haversine formula and filters by open status and branch capabilities (Step 04) to dispatch the closest qualified branch with an Estimated Time of Arrival (ETA) for **Wayline** and **Locentra** (Step 05).

## Architecture & Data Flow

<div align="center">
  <img src="assets/architecture-data-flow.gif" alt="Real-Time Session, Bilingual NLP, and Geospatial Data Flow" width="850">
</div>

**Plain-English Explanation:** This four-layer view maps how live conversational traffic moves across the stack: real-time WebSocket turns enter at the top, session memory preserves multi-turn context in the second layer, the Haversine geospatial engine resolves physical branch routing in the third layer, and structured telemetry feeds **Wayline**, **Shieldra**, and **Locentra** at the bottom.

> [!IMPORTANT]
> This repository is a clean, zero-private-IP open-source extraction of generic session, bilingual Natural Language Processing (NLP), and geospatial routing primitives—containing zero private Lodeeka prompts or customer data.

## Quick Start

```bash
pip install -e ".[dev]"
pytest -v --tb=short
python -m realtime_voice_geospatial_kit --simulate-session
```

<details>
<summary><strong>Click to expand sample multi-turn bilingual CLI JSON output</strong></summary>

```json
{
  "session_id": "ws-demo-01",
  "carried_slots": {
    "required_capability": "french_support"
  },
  "steps": [
    {
      "turn": 1,
      "resolution": {
        "detected_language": "fr",
        "canonical_intent": "find_nearest_branch",
        "confidence": 0.97
      },
      "nearest_branch": {
        "branch_id": "BR-HFX-01",
        "name": "Halifax Waterfront Hub",
        "distance_km": 0.452
      }
    }
  ]
}
```

</details>

## Design Decisions, Tradeoffs & Known Limitations

- **Deterministic Lexicon Over Heavy NLP Models**: Accent-normalized lexical disambiguation runs in sub-millisecond latency with zero GPU or external API dependency, making it ideal as a fast pre-routing and fallback layer.
- **Pinned-Turn Protection During Compaction**: When a session exceeds `max_turns` or `max_tokens`, `SessionMemoryManager` evicts the oldest unpinned turns first so critical verification facts never drop.
- **Great-Circle Haversine + Configurable City Speed**: Provides instant offline distance and drive-time ranking without external mapping API latency or per-call billing.
- **Known Scope Boundary**: Drive-time estimates use an average urban speed heuristic rather than live traffic feeds; production deployments can pair top-K Haversine candidates with a live routing API.

## Scoped Pull Request History

| PR | Branch | Scope |
|---|---|---|
| [#1](https://github.com/lois4801/realtime-voice-geospatial-kit/pull/1) | `feat/core-schemas` | `GeoCoordinate`, `BranchLocation`, `SessionState`, `MemoryWindowConfig`, and `BilingualResolution` schemas + tests |
| [#2](https://github.com/lois4801/realtime-voice-geospatial-kit/pull/2) | `feat/core-engine` | `SessionMemoryManager`, `BilingualDisambiguator` (EN/FR + code-switching), and Haversine `GeospatialBranchRouter` |
| [#3](https://github.com/lois4801/realtime-voice-geospatial-kit/pull/3) | `feat/cli-and-audit` | Multi-turn bilingual CLI simulator, NDJSON telemetry audit logger, and integration tests |
| [#4](https://github.com/lois4801/realtime-voice-geospatial-kit/pull/4) | `docs/animated-readme-and-architecture` | Dark/Light animated SVG hero banners, 2 studio-grade animated GIFs, and executive `README.md` |

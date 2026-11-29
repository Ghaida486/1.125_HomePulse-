# Course concepts demonstrated by HomePulse

Based on the [Fall 2026 lecture descriptions](https://onexi.org/lectures.html),
reviewed November 29. This is a mapping to relevant concepts, not a claim that every
lecture topic is a final-project requirement.

| Course topic | HomePulse evidence |
|---|---|
| External APIs: explicit schemas, configuration, retries and mocked tests (September 22) | `eia_api.py` filters residential data, validates units/schema, bounds pagination/retries and keeps credentials local. `test_eia_api.py` exercises failures. A live connection remains pending key setup. |
| Staged data pipelines, validation and reconciled summaries (September 24) | Source checks → SQLite/JSON candidate → contract checks → dated archive → atomic promotion, with run receipts and row counts. |
| SQLite storage | Prepared observations and forecasts are persisted outside the public interface. |
| Explicit fallback policies and verification (October 22) | Failed refreshes preserve saved data; browser loading falls back from an invalid active asset to the bundled previous snapshot. This applies the fallback concept, not a claim of an LLM-provider implementation. |
| Intent → specification → construction → verification → deployment/improvement | Renter planning problem, documented architecture, working comparison interface, tests, evaluation reports and a public deployment. |

The final should demonstrate these with one understandable user decision and show
the actual checks. Adding unrelated RAG, agents or embeddings would not resolve the
remaining household-accuracy question. Priorities remain obtaining suitable monthly
observations, collecting real user feedback, verifying the live API connection and
making the final demo clear. An API improves data access, not model accuracy by itself.

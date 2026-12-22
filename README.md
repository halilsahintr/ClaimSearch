# ClaimSearch V8 — Scientific Literature Retrieval

An academic NLP and information retrieval project for retrieving papers relevant to a scientific claim. Built for Afyon Kocatepe University, Computer Engineering.

## V8 final validation update (22 December 2026)
Apply this cumulative update to a complete V4–V7 installation. See [V8 installation](docs/V8_KURULUM.md).
- Smart search retains its conservative relevance gate; when empty, the interface offers explicit BM25 or MiniLM retrieval without repeating the online request, clearly labeling the unfiltered candidates.
- User-facing BM25 omits zero-score padding. Raw BEIR rankings and official experiment remain unchanged; all 300 test queries were reproduced with the local MiniLM weights.
- V7 account database/session and preferences are preserved. Test accounts and browser caches are not included.
- New tests and the separate smart-coverage audit are included. See [V8 verification](docs/V8_TEST_RAPORU.md).

## V7 update (22 December 2026)
Overlay this update on an existing complete V4/V5/V6 folder. See [V7 guide](docs/V7_KURULUM.md).
- Query language is always selected manually (Turkish by default); available result counts are 5, 10 and 20.
- Site search exposes Smart, BM25 and MiniLM cosine retrieval. The online tab is independent of the selected site method.
- Uses a new empty account database and new session cookie. Old users, saves and requests are not migrated. Old account database remains on disk for deliberate removal. No demo accounts bundled.
- Keeps the V6 official BEIR evaluation and error analysis intact.

## V6 update (historical)
Apply this archive directly to an existing complete V4 or V5 installation, next to `run.py`. Keep models, data, embeddings and .venv; no new dependencies or model weights. See [V6 installation and reproduction guide](docs/V6_KURULUM.md).

- Visible Settings button and Settings shortcut in the profile menu; Ocean is the default for first-time visitors and new accounts. Saved preferences remain unchanged.
- Optional accounts, saved articles, password recovery codes, article requests, two distinct result tabs. Online search is an extension, not part of the academic benchmark.
- 199 language/script options excluding Kurdish (Kurmanji and Sorani) and Hebrew; Turkish and English UI bundled. Other translations use the existing offline model and cache.
- Site search uses only the fixed SciFact corpus. Online results never enter that benchmark.
- The academic performance page foregrounds the two required methods at Recall@5 on the 300 BEIR test queries and 339 positive judgments. RRF is supplementary.

| Method | Recall@5 | Precision@5 | MRR@5 | nDCG@5 |
|---|---:|---:|---:|---:|
| BM25 | 72.84% | 15.80% | 61.32% | 63.60% |
| MiniLM cosine | 60.18% | 13.53% | 50.77% | 52.35% |
| Hybrid RRF (extra) | 68.77% | 15.07% | 59.75% | 61.15% |

Reproduce: `python -m claimsearch.evaluate_beir`. Source: [BEIR/SciFact](https://huggingface.co/datasets/BeIR/scifact), [official judgments](https://huggingface.co/datasets/BeIR/scifact-qrels), [local provenance](data/BEIR_QRELS_SOURCE.md). Results and error examples are in `results/` and the performance screen. Older scores on 188 evidence-bearing claims are a distinct evaluation, not comparable directly.

## Features

- **SciFact:** fixed benchmark of 5,183 scientific abstracts, 809 training, 300 development and 300 test claims. BM25, MiniLM cosine similarity and reciprocal rank fusion.
- **Live literature:** OpenAlex and PubMed search in parallel (Semantic Scholar optional with key); relevance filtering using MiniLM and content terms; source labels, publication year and canonical links.
- **Cached literature:** persistent SQLite storage, DOI/title-based deduplication, cached live results for repeated queries; excluded from the SciFact tab and benchmark. Identical live queries reuse cache for 24 hours (partial failures retry after five minutes); refresh manually to query again. No unsolicited background collection.
- **199 language/script choices**, including Turkish; no Kurdish or Hebrew. Local translation; English and Turkish UI bundled, other UI languages generated and cached on demand.
- Local models: no implicit Hugging Face downloads. Original English source remains available.
- Saved papers, CSV export, evaluation dashboard, FastAPI docs.

## Optional update of an existing V3 installation (Windows)
1. Stop the running server with Ctrl+C.
2. Extract the V4 update ZIP **into the existing ClaimSearch_V3 folder**, next to run.py. Replace the matching files.
3. Keep models/, the existing virtual environment (.venv), supplemental model archives and data/live.sqlite3. No new dependencies or model weights are required.
4. Open **Command Prompt (CMD)** in that folder:
```cmd
.venv\Scripts\python.exe run.py
```
Open http://127.0.0.1:8000 and refresh with Ctrl+F5.

The V6 interface presents site and online result tabs for the same query, with a conservative relevance gate on user-facing retrieval. The fixed-corpus benchmark evaluates raw rankings without this gate. A zero result is not evidence that a claim is false.

## First installation on Windows (CMD, Python 3.11)
1. Extract `ClaimSearch_V4_Paket_1.zip`.
2. Place `ClaimSearch_V4_Paket_2.zip` and `ClaimSearch_V4_Paket_3.zip` inside the extracted ClaimSearch_V4 folder, next to run.py. Do not extract the two supplemental ZIPs.
3. Open CMD there and run:
```cmd
py -3.11 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe run.py
```
Open http://127.0.0.1:8000. The first run verifies and assembles the local model files automatically. No model downloads. Python dependencies need internet on first install. Keep at least 8 GB of free disk space including the archives, model assembly and Python dependencies. No BAT file.
NLLB stored as FP16; original MiniLM weights unchanged. NLLB revision f8d333a098d19b4fd9a8b18f94170487ad3f821d; MiniLM revision b207367332321f8e44f96e224ef15bc607f4dbf0. Model licenses below.
Linux: `python3 -m venv .venv`, `./.venv/bin/python -m pip install -r requirements.txt`, `./.venv/bin/python run.py`.
## Live sources
Enter a scientific claim and search. Switch to the online results tab; the site tab is independent of online search. Previously fetched live results may be reused from the online query cache.

Online retrieval sends the English search query to external providers; the SciFact backend itself does not (the main interface requests both tabs, including the online one). Provider APIs may impose quotas, return 429, require keys, or omit abstracts. The UI identifies unavailable providers and falls back to available sources or cached data. Configure optional credentials as environment variables, for example `export SEMANTIC_SCHOLAR_API_KEY=...` (never commit keys). Also supported: `OPENALEX_API_KEY`, `NCBI_API_KEY`. No bulk scraping, no full-text access. Database: `data/live.sqlite3` (excluded from Git).

Official API references: [OpenAlex](https://help.openalex.org/api/), [Semantic Scholar](https://api.semanticscholar.org/api-docs/), [PubMed E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/).

## Historical V1/V3 benchmark results (SciFact dev, English)
188 evidence-bearing development claims, 112 excluded without evidence. Not live-search metrics and not official test-set scores.

| Method | Recall@10 | MRR@10 | nDCG@10 | Recall@20 |
|---|---:|---:|---:|---:|
| BM25 | .9158 | .7822 | .8110 | .9437 |
| MiniLM | .8168 | .6750 | .7064 | .8684 |
| Hybrid RRF | .9184 | .7710 | .8015 | .9662 |

Retrieval scores indicate relevance, not scientific truth. Machine translation can misinterpret technical terms. Full papers are not included; external articles may have no abstract. Live collection is separate from the fixed experimental corpus. No systematic evaluation of cross-lingual or live search relevance yet.

## Repository and distribution

Commit source, benchmark data (preserved source license), embeddings, notebook, docs and tests. Never commit the model weights, ZIPs, virtual environment, local database or secrets. Publish the three package archives as separate GitHub Release assets, subject to their licenses. If publishing the project, retain all third-party notices and restrict NLLB weights to noncommercial use. Source repository alone is intentionally small.

## Tests
```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```
Complete tests need the installed model bundle. Model-free CI: `python -m unittest tests.test_api tests.test_core tests.test_translation tests.test_live tests.test_relevance tests.test_v5 tests.test_v8 -v`. `python -m tests.live_translation` exercises the local model. API docs: `/docs`.

## Sources and licenses
- Wadden et al. (2020), [SciFact](https://aclanthology.org/2020.emnlp-main.609/). Corpus ODC-By 1.0; claims/evidence CC BY 4.0. See `data/SOURCE_LICENSE.md`.
- [MiniLM](https://huggingface.co/sentence-transformers/multi-qa-MiniLM-L6-cos-v1), Apache-2.0.
- [NLLB-200 distilled 600M](https://huggingface.co/facebook/nllb-200-distilled-600M), CC BY-NC 4.0, research model (noncommercial distribution/use). Weight storage converted to FP16; no retraining.
- Live API content remains subject to provider terms and article rights. Do not redistribute the cached database indiscriminately.
- Prior V1/V2 academic documentation is preserved in `docs/`; V8 is the current update.

Türkçe V6 güncelleme: [docs/V6_KURULUM.md](docs/V6_KURULUM.md).

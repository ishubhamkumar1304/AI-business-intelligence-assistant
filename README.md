# InsightDesk — AI Business Intelligence Assistant

A natural-language analytics assistant that retrieves supported business intents, routes questions to trusted SQL reports or a reporting knowledge base, and displays answers with source evidence.

**Author:** Shubham Kumar | B.Tech Computer Science and Engineering

## Highlights

- Natural-language query routing using TF-IDF weighted retrieval and cosine similarity.
- Read-only SQLite analytics with six predefined business reports.
- Retrieval of reporting definitions, dataset scope and limitations from a small knowledge base.
- Citations to source data and transparent SQL queries.
- Abstention when retrieval similarity is below the configured threshold.
- Optional local Ollama narration for CLI answers.
- Responsive, no-key browser assistant deployable on GitHub Pages.

## Architecture

```mermaid
flowchart TD
 Q[Business question] --> R[TF-IDF retrieval]
 R --> M{Supported intent?}
 M -->|Yes| T[SQL report or knowledge entry]
 M -->|No| A[Ask for a supported query]
 T --> E[Answer with source evidence]
 E --> L[Optional local LLM narration]
```

The Python pipeline executes predefined SELECT queries against an in-memory SQLite database. It exports the report tables and retrieval index to a static web app. The browser performs the same retrieval and displays the exported results. This avoids requiring server hosting or credentials.

## Run locally

```bash
python -m pip install -r requirements.txt
python assistant.py "which region performed best"
python assistant.py --export
python -m unittest discover -s tests -v
python -m http.server 8000 --directory docs
```

Open http://localhost:8000.

### Optional LLM narration

If you have Ollama running locally and an installed model, provide its name:

```bash
python assistant.py "revenue by region" --ollama-model YOUR_INSTALLED_MODEL
```

The model receives the retrieved question and evidence, and returns a narrative alongside the original result. Generated narratives require review. This optional route is separate from the static demo; no model installation, live Ollama execution or hosted LLM is included.

## Questions to try

| Question | Retrieved report |
|---|---|
| Show business overview | Revenue, gross profit, orders and margin |
| Revenue by region | Regional performance |
| Revenue by category | Product performance |
| Monthly revenue trend | Monthly sales and gross profit |
| Gross margin by category | Category profitability |
| Average order value | Regional order value |
| How is gross margin calculated? | Reporting definition |

## Verified data

The included dataset contains 24 fictional sales orders, four regions, three product categories, and six reporting months. Total revenue is INR 699,500. North is the highest-revenue region in the fixture, with INR 191,000.

The full dataset and all supported intents are documented under data/. The example_answers.json file is generated from the actual Python pipeline.

## GitHub deployment

1. Create a public repository named ai-business-intelligence-assistant.
2. Upload the extracted directory contents and retain the folder paths.
3. Open Settings > Pages.
4. Choose Deploy from a branch, main, /docs and Save.
5. Open your published Pages URL.

After modifying the data, run `python assistant.py --export` and commit docs/data.js and outputs/example_answers.json.

## Repository structure

| Path | Purpose |
|---|---|
| assistant.py | Retrieval index, SQL analytics, CLI and optional local LLM |
| data/ | Sales CSV, six intent definitions and three knowledge entries |
| docs/ | Standalone web assistant and generated retrieval index |
| outputs/ | Reproducible example answers |
| tests/ | Automated retrieval, abstention and financial aggregation checks |
| requirements.txt | Python dependency |

## Limitations and interview discussion

This is a bounded retrieval and tool-routing prototype. Similarity is a lexical match score, not calibrated confidence; unsupported or ambiguous questions containing familiar words can be misrouted. The dataset covers fictional historical sales only. SQL reports are predefined, rather than generated dynamically. The browser uses precomputed aggregates; Python runs SQL locally. The optional narration integration does not independently validate model statements.

Discuss how source evidence reduces unsupported answers, how TF-IDF routing differs from semantic embeddings, and how a production system could incorporate retrieval evaluation, semantic indexing, role-based data access and human review. No LangChain integration, production deployment or real company data is claimed.

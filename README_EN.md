[한국어](README.md) | [English](README_EN.md)

# Book Writing Agent

A system where multiple AI agents collaborate to automatically write a full book.  
Supports **LangGraph**-based Ollama / Gemini / Claude providers.

[Library: browse generated books](https://eunbijoel.github.io/book_agent/)

Browser: http://127.0.0.1:8080

## Project structure

```
book_agent/
├── main.py                  ← CLI entry point
├── experiment_runner.py     ← Model comparison experiment runner (generates comparison.md)
├── pyproject.toml           ← Package · dependency config
│
├── agent/                   ← Book generation engine
│   ├── agents/              ← 6 AI agents
│   ├── prompts/             ← Per-agent prompts
│   ├── workflows/           ← LangGraph workflow + state + output management
│   ├── configs/             ← models.yaml
│   ├── providers/           ← Ollama / Gemini / Claude / OpenAI
│   └── inputs/              ← URL · HTML · file · data source extraction
│
├── web/                     ← Web admin app (FastAPI)
│   ├── app.py               ← FastAPI app
│   ├── paths.py             ← Shared path constants
│   ├── routes/              ← Dashboard, TOC, Pipeline, Outputs, Reader
│   ├── services/            ← Provider runs, library generation, book scanning
│   ├── templates/           ← Jinja2 HTML templates (dashboard.html, etc.)
│   └── static/              ← CSS, JavaScript
│
├── library/                 ← Static library site generator (GitHub Pages)
│   ├── generator.py
│   └── templates/           ← Library landing + book reader HTML templates
│
├── docs/ evaluation_criteria_research.md  ← Evaluation criteria research (G-Eval, etc.)
│
├── outputs/                 ← Generated artifacts (chapter markdown, evaluation JSON, reports)
└── tests/
```

---

## Quick start

### 1. Web UI (recommended)

```bash
pip install -e ".[web]"
uvicorn web.app:app --reload --port 8080
```

Open `http://localhost:8080` in the browser:

| Page | Features |
| --- | --- |
| **Dashboard** `/` | TOC count, generated book count, running jobs |
| **TOC management** `/toc/` | Create · edit · delete TOC, dynamically add/remove chapters |
| **Pipeline** `/pipeline/` | Choose provider · model · TOC, then generate a book |
| **Job log** `/pipeline/job/{id}` | Real-time WebSocket logs |
| **Outputs** `/outputs/` | Browse · delete generated books |
| **Reader** `/reader/{slug}/{chapter}` | Read by chapter |


### 2. CLI

```bash
# Generate from a topic only
python3 main.py --provider gemini --topic "topic" --lang ko --test-mode

# Generate from HTML/file sources
python3 main.py --provider claude \
  --input-file agent/inputs/page.html \
  --topic "Semiconductor AI Assistant Guide" --chapters 3 --test-mode

# Use a TOC JSON
python3 main.py --provider ollama --toc ./my-toc.json --model qwen2.5:7b
```

---

## Workflow

```mermaid
graph LR
    subgraph INPUT["Input"]
        TOC["TOC JSON"]
        SRC["URL / File"]
        UI["Web UI / CLI"]
    end

    subgraph AGENT["agent/"]
        MAIN["main.py"]
        INP["inputs/"]
        BW["workflows"]
        PRV["providers/"]
    end

    subgraph OUT["outputs/"]
        CH["chapters"]
        EVAL["evaluations"]
    end

    subgraph WEB["web/ :8080"]
        DASH["Dashboard"]
    end

    subgraph LIB["library/"]
        GHP["GitHub Pages"]
    end

    TOC --> MAIN
    SRC --> INP --> MAIN
    UI --> MAIN
    MAIN --> BW --> PRV --> CH
    CH --> EVAL
    CH --> DASH
    CH --> LIB --> GHP
```
### Book Writing Agent run page 
<img width="1207" height="791" alt="image" src="https://github.com/user-attachments/assets/ac1291db-901c-45f3-91ca-f9fe65b5e3e4" />

---

## Agent pipeline

```
[Planning] → [Research] → [Writing] → [Review] ⇄ [Writing] → [Edit] → [Evaluate] ⇄ [Writing] → Chapter complete
```

| Agent | Role | File |
|----------|------|------|
| Planning | Chapter design, tone · structure | `agent/agents/planning_agent.py` |
| Research | Collect facts · background | `agent/agents/research_agent.py` |
| Writing | Draft writing | `agent/agents/writing_agent.py` |
| Reviewer | Fact · consistency review | `agent/agents/reviewer_agent.py` |
| Editor | Polish style | `agent/agents/editor_agent.py` |
| Evaluator | Score 0–100; rewrite if below 55 | `agent/agents/evaluator_agent.py` |

---
## Evaluation system

When input is a URL/file, **source faithfulness** evaluation is added.

| Category | Details |
|------|------|
| **LLM quality** | G-Eval-style 6 dimensions (content, coherence, coverage, clarity, engagement, relevance) |
| **Quantitative metrics** | Target word-count ratio, TTR, 5-gram repetition rate |
| **Source faithfulness** | For URL/file input — hallucination · omissions · key-point coverage |
| **Final score** | LLM 70% + quantitative adjustment 30% |

Details: `docs/evaluation_criteria_research.md`

## Model comparison results

**Setup:** Semiconductor AI assistant HTML input · 3 chapters · 2,000 words/chapter target · Korean (2026-06-16)  

| Metric | Gemini 2.5 Flash | DeepSeek-Coder-V2 | Claude Sonnet 4.6 |
|------|:----------------:|:-----------------:|:-----------------:|
| **Quality score** | **91.2** | 80.3 | 76.7 |
| **Source faithfulness** | 4.6 | **89.1** | 5.0 |
| **Total words** | **8,912** | 1,117 | 2,916 |
| **Target attainment** | 149% | 18.6% | 48.6% |
| **Generation time** | **25.5 min** | 59.5 min | 42.8 min |

**Summary**

- Cloud APIs (Gemini, Claude) score **high on writing quality** but barely reflect a short HTML source (faithfulness ~5).
- Local **DeepSeek** had high source faithfulness but was weak on **length · speed**.
- Three large Ollama models failed on **structured JSON · Korean Planning** — locally, DeepSeek-Coder-V2 is practical.
---

## References

This project was built by analyzing the repository below and redesigning the architecture.

> **prof-lijar / orchast_agent — book-writer**  
> [https://github.com/prof-lijar/orchast_agent/tree/master/book-writer](https://github.com/prof-lijar/orchast_agent/tree/master/book-writer)

It references the original core ideas (Ollama local LLM + sequential agent pipeline + TOC-based chapter generation), while the full architecture is implemented on LangGraph.

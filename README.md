# Leibniz Lab – Technical Assessment

## Project Overview

This project investigates the integration of Large Language Model (LLM) generated facts with symbolic reasoning using PyReason and the YAGO3-10 knowledge graph.

The implementation uses the Google Gemini API to generate candidate facts, grounds them in existing knowledge graph relationships, and prepares them for logical inference using PyReason.

## Technologies Used

- Python 3.13
- PyReason 3.8.0
- Google Gemini API
- Pandas
- NetworkX
- YAGO3-10 Knowledge Graph
- JSON and GraphML

## Repository Structure

- **data/** — YAGO3-10 datasets and GraphML knowledge graph.
- **rules/** — Five logical rules in PyReason-compatible JSON format.
- **scripts/** — Python scripts for dataset preparation, LLM integration, and inference.
- **outputs/** — LLM-generated candidates, prepared facts, and associated metadata.
- **requirements.txt** — Required Python dependencies.
- **FINDINGS.md** — Methodology, preliminary findings, and limitations.
- **README.md** — Project documentation and execution instructions.
- **.gitignore** — Files excluded from version control.

## Knowledge Graph

The YAGO3-10 training dataset contains:

| Metric | Count |
|---|---:|
| Relationship facts | 1,079,040 |
| Unique entities | 123,143 |
| Relationship types | 37 |
| Directed graph edges | 792,604 |

The dataset was converted into GraphML using NetworkX, preserving multiple relationships between entities as edge attributes.

## Logical Rules

Five logical rules were developed:

| Rule | Inferred Relationship | Supporting Relationships |
|---|---|---|
| R1 | bornInRegion | wasBornIn, isLocatedIn |
| R2 | educationAssociatedWithRegion | graduatedFrom, isLocatedIn |
| R3 | hasAcademicGrandAdvisor | hasAcademicAdvisor |
| R4 | actedUnderDirector | actedIn, directed |
| R5 | hasGrandchild | hasChild |

## Installation and Configuration

Create a Python virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the project root and configure your Gemini API key:

```env
GEMINI_API_KEY=your_api_key_here
```

The `.env` file is excluded from version control to protect confidential API credentials.

## Execution Instructions

Run the following scripts sequentially from the project root.

**1. Download the dataset**

```bash
python scripts/download_dataset.py
```

**2. Analyze the dataset**

```bash
python scripts/analyze_dataset.py
```

**3. Create the GraphML knowledge graph**

```bash
python scripts/create_graph.py
```

**4. Generate candidate facts using Gemini**

```bash
python scripts/generate_facts.py
```

**5. Prepare PyReason-compatible facts**

```bash
python scripts/prepare_facts.py
```

**6. Execute PyReason inference**

```bash
python scripts/run_inference.py
```

## LLM Fact Generation

The Gemini API generated 24 candidate facts across the five logical rules. Candidate facts were filtered to exclude existing training facts, unsupported relationships, and incompatible entity identifiers.

Five facts were retained and converted into PyReason-compatible JSON format.

## Current Results and Limitations

The complete knowledge graph, five logical rules, and five LLM-generated facts were successfully loaded into PyReason.

Inference execution was discontinued due to substantial computational overhead during the initial timestep. Successful rule firing and final inference outputs remain pending.

Further details are available in FINDINGS.md.

## Resources

- PyReason: https://pyreason.syracuse.edu/
- YAGO3-10: https://huggingface.co/datasets/VLyb/YAGO3-10
- Google Gemini API: https://ai.google.dev/

## Author

Rohan Tambe

Computer Science | Syracuse University

Leibniz Lab Technical Assessment — November 2026
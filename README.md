
# Leibniz Lab – Technical Assessment

## Project Overview

This project investigates the integration of Large Language Model (LLM) generated facts with symbolic reasoning using PyReason and the YAGO3-10 knowledge graph.

The implementation uses the Google Gemini API to generate candidate facts, grounds them in existing knowledge graph relationships, and performs logical inference using PyReason to derive new relationships.

## Technologies Used

- Python 3.13
- PyReason 3.8.0
- Google Gemini API
- Pandas
- NetworkX
- YAGO3-10 Knowledge Graph
- JSON, CSV, and GraphML

## Repository Structure

- **data/** — YAGO3-10 datasets, complete GraphML knowledge graph, and targeted inference graph.
- **rules/** — Five logical rules in PyReason-compatible JSON format.
- **scripts/** — Python scripts for dataset preparation, LLM integration, and inference.
- **outputs/** — LLM-generated candidates, prepared facts, associated metadata, and PyReason inference outputs.
- **requirements.txt** — Required Python dependencies.
- **FINDINGS.md** — Methodology, experimental findings, and limitations.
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

A targeted knowledge graph was subsequently constructed by extracting existing YAGO relationships relevant to the accepted LLM-generated facts. This reduced computational overhead during inference while retaining the supporting relationships required to ground the five logical rules.

The targeted knowledge graph contains 37 nodes, 17 directed edges, and 17 supporting YAGO facts. The complete knowledge graph is also retained in the repository.

## Logical Rules

Five logical rules were developed:

| Rule | Inferred Relationship | Supporting Relationships |
|---|---|---|
| R1 | bornInRegion | wasBornIn, isLocatedIn |
| R2 | educationAssociatedWithRegion | graduatedFrom, isLocatedIn |
| R3 | hasAcademicGrandAdvisor | hasAcademicAdvisor |
| R4 | actedUnderDirector | actedIn, directed |
| R5 | hasGrandchild | hasChild |

All five rules are stored in `rules/rules.json` in PyReason-compatible JSON format.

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

To generate new LLM facts, create a `.env` file in the project root and configure your Gemini API key:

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
python scripts/generate_facts.py --rule all
```

Candidate facts can also be generated for an individual rule without modifying candidates associated with the remaining rules:

```bash
python scripts/generate_facts.py --rule R4
```

**5. Prepare PyReason-compatible facts**

```bash
python scripts/prepare_facts.py
```

**6. Create the targeted inference graph**

```bash
python scripts/create_inference_graph.py
```

**7. Execute PyReason inference**

```bash
python scripts/run_inference.py
```

### Reproducing the Recorded Results

The repository contains the previously generated LLM candidates and knowledge graph files. Therefore, the recorded inference can be reproduced without additional LLM API calls by executing:

```bash
python scripts/prepare_facts.py
python scripts/create_inference_graph.py
python scripts/run_inference.py
```

## LLM Fact Generation

The Google Gemini API was used to generate candidate facts across the five logical rules. Gemini 3.8 Flash was used for the initial generation, and Gemini 3.5 Flash Lite was subsequently used to generate additional candidates for R4.

Following the replacement of the original R4 candidates, the final candidate dataset contained 23 facts.

Candidate facts were filtered to exclude existing training facts, incompatible entity identifiers, and facts without supporting knowledge graph relationships.

Twelve facts were retained and converted into PyReason-compatible JSON format, providing input coverage for all five logical rules.

## Results

PyReason successfully loaded the targeted knowledge graph, five logical rules, and twelve LLM-generated facts.

Inference converged at timestep 0 after two fixed-point iterations. All five logical rules successfully fired, producing 27 inferred relationships.

| Metric | Result |
|---|---:|
| Stored LLM candidates | 23 |
| Accepted LLM facts | 12 |
| Excluded candidates | 11 |
| Supporting YAGO facts | 17 |
| Targeted graph nodes | 37 |
| Targeted graph edges | 17 |
| Logical rules successfully fired | 5/5 |
| Inferred relationships | 27 |
| Total edge trace records | 56 |
| Logical inconsistencies detected | 0 |
| Fixed-point iterations | 2 |

### Rule-Level Results

| Rule | Accepted LLM Facts | Inferred Relationships |
|---|---:|---:|
| R1 | 2 | 6 |
| R2 | 3 | 9 |
| R3 | 2 | 6 |
| R4 | 4 | 4 |
| R5 | 1 | 2 |
| **Total** | **12** | **27** |

All 27 inferred relationships transitioned from an unknown interval of [0,1] to [1,1] under the supplied premises.

The inference outputs are stored in `outputs/inference_edges.csv` and `outputs/inference_nodes.csv`. The edge trace identifies the responsible rule and supporting relationships for each inferred conclusion.

## Limitations

- Inference over the complete knowledge graph encountered substantial computational overhead. A targeted subset of YAGO3-10 was therefore used for the final inference.
- LLM-generated facts were checked for structural compatibility and supporting knowledge graph relationships, but their real-world accuracy was not independently verified.
- Duplicate detection was performed against the YAGO3-10 training dataset.
- LLM-generated candidates may vary between API calls.

Further details are available in `FINDINGS.md`.

## Resources

- PyReason: https://pyreason.syracuse.edu/
- YAGO3-10: https://huggingface.co/datasets/VLyb/YAGO3-10
- Google Gemini API: https://ai.google.dev/

## Author

Rohan Tambe

Computer Science | Syracuse University

Leibniz Lab Technical Assessment — November 2026

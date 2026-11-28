
import json
import re
import pandas as pd
from pathlib import Path

print("Preparing PyReason facts...")

# Load the YAGO knowledge graph dataset
df = pd.read_csv("data/train.csv", dtype=str)

# Load Gemini-generated candidate facts
with open("outputs/llm_candidates.json", encoding="utf-8") as file:
    candidates = json.load(file)

# Store existing YAGO relationships
kg_facts = set(
    zip(df["head"], df["relation"], df["tail"])
)

# PyReason-compatible entity identifier pattern
valid_entity = re.compile(
    r"[a-zA-Z0-9_][a-zA-Z0-9_.@-]*"
)

prepared_facts = []
metadata = []

for index, fact in enumerate(candidates, start=1):

    subject = fact["subject"]
    relation = fact["relation"]
    obj = fact["object"]
    rule = fact["rule_id"]

    # Exclude unsupported entity identifiers
    if not all(
        valid_entity.fullmatch(entity)
        for entity in [subject, obj]
    ):
        continue

    # Exclude facts already present in YAGO
    if (subject, relation, obj) in kg_facts:
        continue

    # Find existing KG relationships that complete the rule
    if rule in [
        "R1_bornInRegion",
        "R2_educationAssociatedWithRegion"
    ]:
        support = df[
            (df["head"] == obj) &
            (df["relation"] == "isLocatedIn")
        ]

    elif rule == "R3_hasAcademicGrandAdvisor":
        support = df[
            (df["head"] == obj) &
            (df["relation"] == "hasAcademicAdvisor")
        ]

    elif rule == "R4_actedUnderDirector":
        support = df[
            (df["tail"] == obj) &
            (df["relation"] == "directed")
        ]

    elif rule == "R5_hasGrandchild":
        support = df[
            (df["head"] == obj) &
            (df["relation"] == "hasChild")
        ]

    else:
        continue

    if support.empty:
        continue

    fact_name = f"gemini_{rule}_{index}"

    prepared_facts.append({
        "fact_text": f"{relation}({subject},{obj})",
        "name": fact_name,
        "start_time": 0,
        "end_time": 0,
        "static": False
    })

    metadata.append({
        **fact,
        "fact_name": fact_name,
        "verification_status": "grounded_in_kg"
    })

# Save PyReason-compatible facts
Path("outputs").mkdir(exist_ok=True)

with open(
    "outputs/llm_facts.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(prepared_facts, file, indent=4)

# Save original sources and provenance
with open(
    "outputs/fact_metadata.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(metadata, file, indent=4, ensure_ascii=False)

print("\nFACT PREPARATION COMPLETE")
print(f"Original candidates: {len(candidates)}")
print(f"Prepared facts: {len(prepared_facts)}")
print("Saved to outputs/llm_facts.json")
print("Saved metadata to outputs/fact_metadata.json")

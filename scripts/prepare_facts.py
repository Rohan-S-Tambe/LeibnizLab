
import json
import re
import pandas as pd
from pathlib import Path
from collections import Counter

print("Preparing PyReason facts...")

df = pd.read_csv("data/train.csv", dtype=str)

with open("outputs/llm_candidates.json", encoding="utf-8") as file:
    candidates = json.load(file)

kg_facts = set(zip(df["head"], df["relation"], df["tail"]))

valid_entity = re.compile(r"[a-zA-Z0-9_][a-zA-Z0-9_.@-]*")

prepared_facts = []
metadata = []
rule_counts = Counter()

for index, fact in enumerate(candidates, start=1):

    subject = fact["subject"]
    relation = fact["relation"]
    obj = fact["object"]
    rule = fact["rule_id"]

    if not all(
        valid_entity.fullmatch(entity)
        for entity in [subject, obj]
    ):
        print(f"Excluded: {subject}, {obj} - unsupported identifier")
        continue

    if (subject, relation, obj) in kg_facts:
        print(f"Excluded: {subject}, {obj} - already in KG")
        continue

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
            (df["relation"] == "hasAcademicAdvisor") &
            (
                (df["head"] == obj) |
                (df["tail"] == subject)
            )
        ]

    elif rule == "R4_actedUnderDirector":
        support = df[
            (df["tail"] == obj) &
            (df["relation"] == "directed")
        ]

    elif rule == "R5_hasGrandchild":
        support = df[
            (df["relation"] == "hasChild") &
            (
                (df["head"] == obj) |
                (df["tail"] == subject)
            )
        ]

    else:
        continue

    if support.empty:
        print(f"Excluded: {subject}, {obj} - no KG support")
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

    rule_counts[rule] += 1

    print(f"Accepted: {relation}({subject},{obj})")

Path("outputs").mkdir(exist_ok=True)

with open(
    "outputs/llm_facts.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(prepared_facts, file, indent=4)

with open(
    "outputs/fact_metadata.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(metadata, file, indent=4, ensure_ascii=False)

print("\nFACT PREPARATION COMPLETE")
print(f"Original candidates: {len(candidates)}")
print(f"Prepared facts: {len(prepared_facts)}")

print("\nFACT COVERAGE BY RULE")

for rule in [
    "R1_bornInRegion",
    "R2_educationAssociatedWithRegion",
    "R3_hasAcademicGrandAdvisor",
    "R4_actedUnderDirector",
    "R5_hasGrandchild"
]:
    print(f"{rule}: {rule_counts[rule]}")

print("\nSaved to outputs/llm_facts.json")
print("Saved metadata to outputs/fact_metadata.json")

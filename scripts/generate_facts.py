
import json
import os
import re
import argparse
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(
    api_key=api_key,
    http_options={"timeout": 60000}
)
model = "gemini-3.5-flash-lite"

# Command-line arguments
parser = argparse.ArgumentParser(
    description="Generate LLM facts for YAGO3-10 logical rules."
)

parser.add_argument(
    "--rule",
    choices=["R1", "R2", "R3", "R4", "R5", "all"],
    default="all"
)

args = parser.parse_args()

# Load YAGO knowledge graph
df = pd.read_csv("data/train.csv", dtype=str)

kg_facts = set(zip(df["head"], df["relation"], df["tail"]))

valid_entity = re.compile(r"[a-zA-Z0-9_][a-zA-Z0-9_.@-]*")

RULE_TASKS = [
    {
        "name": "R1_bornInRegion",
        "anchor": "isLocatedIn",
        "relation": "wasBornIn",
        "instruction": (
            "Generate people born in the listed locations. "
            "Use the listed locations as objects of wasBornIn."
        )
    },
    {
        "name": "R2_educationAssociatedWithRegion",
        "anchor": "isLocatedIn",
        "relation": "graduatedFrom",
        "instruction": (
            "Generate people who graduated from the listed "
            "universities. Use the universities as objects."
        )
    },
    {
        "name": "R3_hasAcademicGrandAdvisor",
        "anchor": "hasAcademicAdvisor",
        "relation": "hasAcademicAdvisor",
        "instruction": (
            "For an existing advisor relationship X to Z, "
            "generate either Z to another advisor Y or "
            "another student W to X."
        )
    },
    {
        "name": "R4_actedUnderDirector",
        "anchor": "directed",
        "relation": "actedIn",
        "instruction": (
            "Generate actors who appeared in the listed films. "
            "Use the exact supplied film identifiers as objects. "
            "Do not repeat any existing actor-film relationships."
        )
    },
    {
        "name": "R5_hasGrandchild",
        "anchor": "hasChild",
        "relation": "hasChild",
        "instruction": (
            "For an existing parent-child relationship X to Z, "
            "generate either Z as a parent of Y or another "
            "person W as a parent of X."
        )
    }
]

# Load previously generated candidates
output_path = Path("outputs/llm_candidates.json")

if output_path.exists():
    with open(output_path, encoding="utf-8") as file:
        all_facts = json.load(file)
else:
    all_facts = []

# Select requested rules
selected_tasks = [
    task for task in RULE_TASKS
    if args.rule == "all"
    or task["name"].startswith(args.rule + "_")
]

for task in selected_tasks:

    print(f"\nGenerating facts for {task['name']}...")

    anchor_rows = df[df["relation"] == task["anchor"]]

    # Select compatible YAGO entity identifiers
    anchor_rows = anchor_rows[
        anchor_rows["head"].str.fullmatch(valid_entity, na=False)
        & anchor_rows["tail"].str.fullmatch(valid_entity, na=False)
    ]

    # Rule 4 requires additional duplicate prevention
    if task["name"] == "R4_actedUnderDirector":

        anchors = anchor_rows.drop_duplicates(
             subset=["tail"]
        ).head(5)

        examples = []

        for row in anchors.itertuples(index=False):

            existing_actors = df[
                (df["relation"] == "actedIn")
                & (df["tail"] == row.tail)
            ]["head"].tolist()

            examples.append({
                "director": row.head,
                "film": row.tail,
                "existing_actors": existing_actors
            })

    else:

        anchors = anchor_rows.head(10)

        examples = [
            {
                "subject": row.head,
                "relation": row.relation,
                "object": row.tail
            }
            for row in anchors.itertuples(index=False)
        ]

    prompt = f"""
You are generating candidate knowledge graph facts.

Rule: {task['name']}
Required relationship: {task['relation']}

Existing YAGO facts:
{json.dumps(examples, ensure_ascii=False)}

Task:
{task['instruction']}

Generate up to five additional factual relationships.

Requirements:
- Use real people, places, institutions or films.
- Connect generated facts to the supplied YAGO entities.
- Preserve the exact supplied YAGO entity identifiers.
- Do not repeat existing relationships.
- Use underscores instead of spaces.
- Entity identifiers must contain only ASCII letters,
  numbers, underscores, periods, hyphens or @.
- Do not invent information.
- Include a supporting source URL for each fact.
- Return fewer facts rather than uncertain facts.

Return JSON in this format:

{{
    "facts": [
        {{
            "subject": "entity_name",
            "relation": "{task['relation']}",
            "object": "entity_name",
            "source_url": "https://example.com"
        }}
    ]
}}
"""

    response = client.models.generate_content(
        model=model,
        contents=prompt,
        config={"response_mime_type": "application/json"}
    )

    result = json.loads(response.text)

    new_facts = []
    seen = set()

    for fact in result.get("facts", [])[:5]:

        subject = fact.get("subject", "")
        relation = fact.get("relation", "")
        obj = fact.get("object", "")

        triple = (subject, relation, obj)

        if relation != task["relation"]:
            continue

        if not all(
            valid_entity.fullmatch(entity)
            for entity in [subject, obj]
        ):
            continue

        if triple in kg_facts or triple in seen:
            continue

        # Ensure R4 uses a supplied YAGO film
        if task["name"] == "R4_actedUnderDirector":
            if obj not in set(anchors["tail"]):
                continue

        seen.add(triple)

        fact["rule_id"] = task["name"]
        fact["origin"] = "Gemini API"
        fact["verification_status"] = "pending"

        new_facts.append(fact)

        print(f"Accepted candidate: {relation}({subject},{obj})")

    # Replace candidates only for the selected rule
    if new_facts:

        all_facts = [
            fact for fact in all_facts
            if fact["rule_id"] != task["name"]
        ]

        all_facts.extend(new_facts)

        output_path.parent.mkdir(exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as file:
            json.dump(
                all_facts,
                file,
                indent=4,
                ensure_ascii=False
            )

    else:
        print("No suitable new candidates. Previous facts preserved.")

    print(f"New candidates received: {len(new_facts)}")

print("\nGemini fact generation complete!")
print(f"Total stored candidates: {len(all_facts)}")
print("Saved to outputs/llm_candidates.json")

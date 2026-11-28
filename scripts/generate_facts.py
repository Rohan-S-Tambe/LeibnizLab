
import json
import os
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv
from google import genai

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("GEMINI_API_KEY not found in .env")

client = genai.Client(api_key=api_key)
model = "gemini-3.8-flash"

df = pd.read_csv("data/train.csv", dtype=str)

RULE_TASKS = [
    {
        "name": "R1_bornInRegion",
        "anchor": "isLocatedIn",
        "relation": "wasBornIn",
        "instruction": "Generate people born in the listed cities. Use the listed cities as objects of wasBornIn."
    },
    {
        "name": "R2_educationAssociatedWithRegion",
        "anchor": "isLocatedIn",
        "relation": "graduatedFrom",
        "instruction": "Generate people who graduated from the listed universities. Use the listed universities as objects of graduatedFrom."
    },
    {
        "name": "R3_hasAcademicGrandAdvisor",
        "anchor": "hasAcademicAdvisor",
        "relation": "hasAcademicAdvisor",
        "instruction": "For each existing advisor relationship X to Z, generate a factual advisor relationship from Z to another academic Y."
    },
    {
        "name": "R4_actedUnderDirector",
        "anchor": "directed",
        "relation": "actedIn",
        "instruction": "Generate actors who appeared in the listed films. Use the listed films as objects of actedIn."
    },
    {
        "name": "R5_hasGrandchild",
        "anchor": "hasChild",
        "relation": "hasChild",
        "instruction": "For each existing parent-child relationship X to Z, generate a factual relationship showing Z as a parent of another person Y."
    }
]

all_facts = []

for task in RULE_TASKS:
    print(f"\nGenerating facts for {task['name']}...")

    anchors = (
        df[df["relation"] == task["anchor"]]
        .head(10)
        .to_dict(orient="records")
    )

    examples = [
        {
            "subject": row["head"],
            "relation": row["relation"],
            "object": row["tail"]
        }
        for row in anchors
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
- Use real people, places, institutions, films or relationships.
- Connect your generated facts to the supplied YAGO entities.
- Do not repeat the supplied facts.
- Do not invent information.
- Include a source URL supporting each fact.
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

    facts = result.get("facts", [])[:5]

    for fact in facts:
        fact["rule_id"] = task["name"]
        fact["origin"] = "Gemini API"
        fact["verification_status"] = "pending"

        if fact.get("relation") == task["relation"]:
            all_facts.append(fact)

    print(f"Candidates received: {len(facts)}")

Path("outputs").mkdir(exist_ok=True)

with open(
    "outputs/llm_candidates.json",
    "w",
    encoding="utf-8"
) as file:
    json.dump(all_facts, file, indent=4, ensure_ascii=False)

print("\nGemini fact generation complete!")
print(f"Total candidates: {len(all_facts)}")
print("Saved to outputs/llm_candidates.json")


import json
import pandas as pd
import networkx as nx

print("Loading YAGO3-10 training data...")

df = pd.read_csv("data/train.csv", dtype=str)

with open("outputs/fact_metadata.json", encoding="utf-8") as file:
    llm_facts = json.load(file)

graph = nx.DiGraph()
supporting_facts = set()

print("\nExtracting relevant KG facts...")

for fact in llm_facts:

    subject = fact["subject"]
    relation = fact["relation"]
    obj = fact["object"]

    graph.add_node(subject)
    graph.add_node(obj)

    # Rules R1 and R2
    if relation in ["wasBornIn", "graduatedFrom"]:

        matches = df[
            (df["head"] == obj) &
            (df["relation"] == "isLocatedIn")
        ]

    # Rule R3
    elif relation == "hasAcademicAdvisor":

        matches = df[
            (df["relation"] == "hasAcademicAdvisor") &
            (
                (df["head"] == obj) |
                (df["tail"] == subject)
            )
        ]

    # Rule R4
    elif relation == "actedIn":

        matches = df[
            (df["tail"] == obj) &
            (df["relation"] == "directed")
        ]

    # Rule R5
    elif relation == "hasChild":

        matches = df[
            (df["relation"] == "hasChild") &
            (
                (df["head"] == obj) |
                (df["tail"] == subject)
            )
        ]

    else:
        continue

    for head, predicate, tail in matches.itertuples(
        index=False, name=None
    ):
        graph.add_edge(head, tail)
        graph[head][tail][predicate] = 1

        supporting_facts.add(
            (head, predicate, tail)
        )

for head, relation, tail in sorted(supporting_facts):
    print(f"{relation}({head},{tail})")

print("\nTARGETED GRAPH SUMMARY")
print(f"LLM facts: {len(llm_facts)}")
print(f"Supporting KG facts: {len(supporting_facts)}")
print(f"Nodes: {graph.number_of_nodes()}")
print(f"Edges: {graph.number_of_edges()}")

nx.write_graphml(graph, "data/inference_graph.graphml")

print("\nTargeted inference graph created successfully!")

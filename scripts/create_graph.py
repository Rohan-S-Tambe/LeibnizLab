
import pandas as pd
import networkx as nx

print("Loading YAGO3-10 training data...")

df = pd.read_csv("data/train.csv", dtype=str)

print("Creating directed knowledge graph...")

graph = nx.DiGraph()

for head, relation, tail in df.itertuples(index=False, name=None):
    graph.add_edge(head, tail)
    graph[head][tail][relation] = 1

print("\nKNOWLEDGE GRAPH SUMMARY")
print(f"Number of nodes: {graph.number_of_nodes():,}")
print(f"Number of edges: {graph.number_of_edges():,}")

print("\nSaving GraphML file...")

nx.write_graphml(graph, "data/yago.graphml")

print("GraphML file saved successfully!")
print("\nKnowledge graph creation complete!")

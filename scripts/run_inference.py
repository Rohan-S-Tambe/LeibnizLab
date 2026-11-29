
import pyreason as pr

print("Starting PyReason inference...")

# Reset PyReason
pr.reset()
pr.reset_rules()

# Configure PyReason
pr.settings.verbose = True
pr.settings.atom_trace = True
pr.settings.graph_attribute_parsing = True
pr.settings.static_graph_facts = False
pr.settings.store_interpretation_changes = True
pr.settings.save_graph_attributes_to_trace = True

# Load the targeted knowledge graph
print("\nLoading targeted knowledge graph...")
pr.load_graphml("data/inference_graph.graphml")

# Load the five logical rules
print("Loading logical rules...")
pr.add_rule_from_json("rules/rules.json")

# Load Gemini-generated facts
print("Loading LLM-generated facts...")
pr.add_fact_from_json("outputs/llm_facts.json")

# Execute logical inference
print("\nRunning PyReason inference...")
interpretation = pr.reason(timesteps=1)

# Retrieve inference traces
node_trace, edge_trace = pr.get_rule_trace(interpretation)

# Save inference outputs
node_trace.to_csv("outputs/inference_nodes.csv", index=False)
edge_trace.to_csv("outputs/inference_edges.csv", index=False)

# Save detailed rule execution trace
pr.save_rule_trace(interpretation, folder="outputs")

print("\nINFERENCE COMPLETE")
print(f"Node trace records: {len(node_trace)}")
print(f"Edge trace records: {len(edge_trace)}")
print("Inference outputs saved successfully.")

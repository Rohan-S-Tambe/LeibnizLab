
import pandas as pd

print("Loading YAGO3-10 dataset...")

df = pd.read_csv("data/train.csv")

print("\nDATASET INFORMATION")
print(f"Total triples: {len(df):,}")
print(f"Unique entities: {pd.unique(
    pd.concat([df["head"], df["tail"]])
).size:,}")
print(f"Unique relations: {df['relation'].nunique():,}")

print("\nDATASET COLUMNS")
print(df.columns.tolist())

print("\nFIRST 10 TRIPLES")
print(df.head(10).to_string(index=False))

print("\nRELATION FREQUENCIES")
print(
    df["relation"]
    .value_counts()
    .to_string()
)

print("\nDataset analysis complete!")

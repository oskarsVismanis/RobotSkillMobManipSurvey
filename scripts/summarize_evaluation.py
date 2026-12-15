import matplotlib.pyplot as plt
from matplotlib.ticker import MultipleLocator

# Data
data = {
    "Accuracy": 33,
    "Benchmark": 14,
    "Computational cost": 8,
    "Energy cost": 2,
    "Execution time": 33,
    "Robustness": 29,
    # "Safety": 0,
    "System-specific metric": 52,
    "Success rate": 75,
    "Transferability": 19,
    "User study": 10,
    # "Validation": 49
    "Use case demonstration": 53
}

# Sort by frequency
data = dict(sorted(data.items(), key=lambda x: x[1], reverse=True))

labels = [name.replace("/", "/\n") for name in data.keys()]
values = list(data.values())

# fig, ax = plt.subplots(figsize=(9, 6))
fig, ax = plt.subplots(figsize=(12, 4.5))

# Bars
bars = ax.barh(
    labels,
    values,
    height=0.6,
    alpha=0.7,
    color="#4C9085",
    edgecolor="black",
    linewidth=0.8
)

# Highest value at the top
ax.invert_yaxis()

# Value labels
for bar, value in zip(bars, values):
    ax.text(
        value + 1,
        bar.get_y() + bar.get_height() / 2,
        str(value),
        va="center",
        fontsize=12
    )

# Axis limits
ax.set_xlim(0, 85)

# Axis ticks
ax.tick_params(axis="x", labelsize=12)
ax.tick_params(axis="y", labelsize=12)

ax.xaxis.set_major_locator(MultipleLocator(10))
ax.xaxis.set_minor_locator(MultipleLocator(5))

# Grid
ax.grid(True, which="major", axis="both", alpha=0.4)
ax.grid(True, which="minor", axis="x", alpha=0.2)
ax.set_axisbelow(True)

# Labels and title
plt.title("Distribution of selected evaluation criteria")
plt.xlabel("Num. of selections", fontsize=13)
plt.ylabel("Evaluation criterion", fontsize=13)

plt.tight_layout()
# plt.savefig("evaluation_statistics.png", dpi=300, bbox_inches="tight")
plt.savefig("evaluation_statistics.pdf", format="pdf", bbox_inches="tight")
plt.show()

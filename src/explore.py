from scipy.io import loadmat 

cell = loadmat("data/B0005.mat",simplify_cells = True)["B0005"]

cycles = cell["cycle"]

print("total cycles:", len(cycles))
print("types:", {c["type"] for c in cycles})


first = next(c for c in cycles if c["type"] == "discharge")
print("fields:", list(first["data"].keys()))
print("capacity (Ah):", first["data"]["Capacity"])

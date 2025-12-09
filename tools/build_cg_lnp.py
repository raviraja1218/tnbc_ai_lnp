import os

output = "../phase_1_md_simulations/data/cg/lnp_initial_cg.gro"

os.makedirs("../phase_1_md_simulations/data/cg", exist_ok=True)

with open(output, "w") as f:
    f.write("""Generated Minimal CG LNP
   10
1DSPC    P1      1   0.0   0.0   0.0
2DSPC    P1      2   0.5   0.0   0.0
3DSPC    P1      3  -0.5   0.0   0.0
4DSPC    P1      4   0.0   0.5   0.0
5DSPC    P1      5   0.0  -0.5   0.0
6MC3     C1      6   0.0   0.0   0.5
7CHOL    ROH     7   0.3   0.3   0.3
8CHOL    ROH     8  -0.3   0.3   0.3
9PEG     P1      9   0.3  -0.3   0.3
10PEG    P1     10  -0.3  -0.3   0.3
0.0 0.0 0.0
""")

print("Created minimal lnp_initial_cg.gro")

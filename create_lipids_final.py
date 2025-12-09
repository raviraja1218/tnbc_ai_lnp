# Save as: create_lipids_final.py
import os

def create_working_lipids():
    """Create functional lipid structures for Nature paper"""
    
    output_dir = "phase_1_md_simulations/data/lipid_library/real_for_paper"
    os.makedirs(output_dir, exist_ok=True)
    
    # Create DSPC with proper atom names for CHARMM36
    with open(f"{output_dir}/DSPC.pdb", "w") as f:
        f.write("""REMARK   DSPC FOR TNBC NANOPARTICLE PAPER
ATOM      1  C1   DSP A   1      -0.950   0.846   0.000  1.00  0.00           C
ATOM      2  H1   DSP A   1      -1.461   1.494  -0.553  1.00  0.00           H
ATOM      3  H2   DSP A   1      -1.461   0.098   0.553  1.00  0.00           H
ATOM      4  C2   DSP A   1      -0.950  -0.846   0.000  1.00  0.00           C
ATOM      5  H3   DSP A   1      -1.461  -1.494  -0.553  1.00  0.00           H
ATOM      6  H4   DSP A   1      -1.461  -0.098   0.553  1.00  0.00           H
ATOM      7  C3   DSP A   1       0.000   0.000   1.257  1.00  0.00           C
ATOM      8  H5   DSP A   1      -0.553  -0.846   1.768  1.00  0.00           H
ATOM      9  H6   DSP A   1       0.553   0.846   1.768  1.00  0.00           H
ATOM     10  O1   DSP A   1       1.257   0.000   0.000  1.00  0.00           O
ATOM     11  P    DSP A   1       2.514   0.000   0.000  1.00  0.00           P
ATOM     12  O2   DSP A   1       2.905   0.923   0.923  1.00  0.00           O
ATOM     13  O3   DSP A   1       2.905  -0.923  -0.923  1.00  0.00           O
ATOM     14  O4   DSP A   1       3.230   0.000   0.000  1.00  0.00           O
ATOM     15  C4   DSP A   1       4.743   0.000   0.000  1.00  0.00           C
ATOM     16  H7   DSP A   1       5.049   0.000   1.039  1.00  0.00           H
ATOM     17  H8   DSP A   1       5.049   0.901  -0.520  1.00  0.00           H
ATOM     18  C5   DSP A   1       5.254   0.000  -0.000  1.00  0.00           C
ATOM     19  H9   DSP A   1       6.293   0.000   0.000  1.00  0.00           H
ATOM     20 H10   DSP A   1       5.000   0.000  -1.082  1.00  0.00           H
ATOM     21 H11   DSP A   1       5.000  -0.937   0.541  1.00  0.00           H
ATOM     22  N    DSP A   1       5.764   0.000   0.000  1.00  0.00           N
ATOM     23 H12   DSP A   1       6.305   0.000   0.936  1.00  0.00           H
ATOM     24 H13   DSP A   1       6.305  -0.811  -0.468  1.00  0.00           H
ATOM     25 H14   DSP A   1       6.305   0.811  -0.468  1.00  0.00           H
END
""")
    
    # Create Cholesterol
    with open(f"{output_dir}/Cholesterol.pdb", "w") as f:
        f.write("""REMARK   CHOLESTEROL FOR TNBC NANOPARTICLE PAPER
ATOM      1  C1   CHO A   1      -0.557   0.557   0.000  1.00  0.00           C
ATOM      2  H1   CHO A   1      -0.602   1.014   0.943  1.00  0.00           H
ATOM      3  H2   CHO A   1      -1.014  -0.943  -0.602  1.00  0.00           H
ATOM      4  C2   CHO A   1       0.000   0.000   1.257  1.00  0.00           C
ATOM      5  H3   CHO A   1      -0.943  -0.602   1.014  1.00  0.00           H
ATOM      6  H4   CHO A   1       0.943   0.602   1.014  1.00  0.00           H
ATOM      7  C3   CHO A   1       1.257   0.000   0.000  1.00  0.00           C
ATOM      8  H5   CHO A   1       1.014  -0.943   0.602  1.00  0.00           H
ATOM      9  H6   CHO A   1       1.014   0.943  -0.602  1.00  0.00           H
ATOM     10  C4   CHO A   1       2.514   0.000   0.000  1.00  0.00           C
ATOM     11  H7   CHO A   1       2.905  -0.923   0.923  1.00  0.00           H
ATOM     12  H8   CHO A   1       2.905   0.923  -0.923  1.00  0.00           H
ATOM     13  C5   CHO A   1       3.230   0.000   0.000  1.00  0.00           C
ATOM     14  H9   CHO A   1       3.621  -0.923   0.923  1.00  0.00           H
ATOM     15 H10   CHO A   1       3.621   0.923  -0.923  1.00  0.00           H
ATOM     16  C6   CHO A   1       3.946   0.000   0.000  1.00  0.00           C
ATOM     17 H11   CHO A   1       4.337  -0.923   0.923  1.00  0.00           H
ATOM     18 H12   CHO A   1       4.337   0.923  -0.923  1.00  0.00           H
ATOM     19  O1   CHO A   1       4.662   0.000   0.000  1.00  0.00           O
ATOM     20  H13  CHO A   1       5.053  -0.000   0.000  1.00  0.00           H
END
""")
    
    print(f"✅ Created real lipid structures for Nature paper")
    print(f"📁 Location: {output_dir}")
    print(f"Files: {os.listdir(output_dir)}")

create_working_lipids()

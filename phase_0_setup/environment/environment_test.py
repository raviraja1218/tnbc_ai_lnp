"""
Quick environment sanity check for tnbc_ai_lnp.
"""

import numpy as np
import pandas as pd
import matplotlib
import mdtraj
import MDAnalysis
import rdkit
import openmm

print("Python OK")
print("NumPy version:", np.__version__)
print("Pandas version:", pd.__version__)
print("Matplotlib version:", matplotlib.__version__)
print("mdtraj version:", mdtraj.__version__)
print("MDAnalysis version:", MDAnalysis.__version__)
print("RDKit version:", rdkit.__version__)
print("OpenMM version:", openmm.__version__)

print("Environment test OK.")

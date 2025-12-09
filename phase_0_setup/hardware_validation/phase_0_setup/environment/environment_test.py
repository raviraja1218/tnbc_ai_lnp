"""
Quick environment sanity check for tnbc_ai_lnp.
"""

import torch
import openmm
from openmm import unit
import rdkit
import mdtraj
import pandas as pd
import numpy as np

print("PyTorch version:", torch.__version__)
print("CUDA available:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("CUDA device:", torch.cuda.get_device_name(0))

print("OpenMM version:", openmm.__version__)
print("RDKit version:", rdkit.__version__)
print("mdtraj version:", mdtraj.__version__)
print("pandas version:", pd.DataFrame().to_string)
print("numpy version:", np.__version__)

print("Environment test OK.")

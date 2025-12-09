from biopandas.pdb import PandasPdb

ppdb = PandasPdb().read_pdb("PEG_unit.pdb")
unit = ppdb.df['ATOM']

# PEG2000 ≈ 45 monomers
N = 45

coords = []
offset = 3.0
for i in range(N):
    shifted = unit.copy()
    shifted['x_coord'] += i * offset
    coords.append(shifted)

import pandas as pd
poly = pd.concat(coords)

ppdb.df['ATOM'] = poly
ppdb.to_pdb("PEG2000.pdb")

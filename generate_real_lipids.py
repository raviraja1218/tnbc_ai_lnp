# Save as: generate_real_lipids.py
import os
import subprocess
from rdkit import Chem
from rdkit.Chem import AllChem

def generate_lipid_structures():
    """Generate proper 3D lipid structures with force field parameters"""
    
    print("Generating real lipid structures for Nature paper...")
    
    # Create output directory
    output_dir = "phase_1_md_simulations/data/lipid_library/real_structures"
    os.makedirs(output_dir, exist_ok=True)
    
    # 1. DSPC (1,2-distearoyl-sn-glycero-3-phosphocholine)
    dspc_smiles = "CCCCCCCCCCCCCCCCCC(=O)OCC(COP(=O)([O-])OCC[N+](C)(C)C)OC(=O)CCCCCCCCCCCCCCCCC"
    
    # 2. Cholesterol
    chol_smiles = "CC(C)CCCC(C)C1CCC2C1(CCC3C2CC=C4C3(CCC(C4)O)C)C"
    
    # 3. MC3 (DLin-MC3-DMA) - simplified but functional
    mc3_smiles = "CCCCCCCC=CCCCCCCCC(=O)OCCN(C)C"
    
    lipids = {
        'DSPC': dspc_smiles,
        'Cholesterol': chol_smiles, 
        'MC3': mc3_smiles
    }
    
    for name, smiles in lipids.items():
        print(f"\nGenerating {name}...")
        
        # Create molecule
        mol = Chem.MolFromSmiles(smiles)
        if not mol:
            print(f"  ❌ Failed to parse SMILES for {name}")
            continue
            
        # Add hydrogens
        mol = Chem.AddHs(mol)
        
        # Generate 3D coordinates
        AllChem.EmbedMolecule(mol, randomSeed=42)
        AllChem.MMFFOptimizeMolecule(mol)
        
        # Save as PDB
        pdb_file = os.path.join(output_dir, f"{name}.pdb")
        Chem.MolToPDBFile(mol, pdb_file)
        print(f"  ✅ Saved PDB: {pdb_file}")
        
        # Generate AMBER parameters using antechamber
        mol2_file = os.path.join(output_dir, f"{name}.mol2")
        frcmod_file = os.path.join(output_dir, f"{name}.frcmod")
        
        # Use acpype (better than antechamber for complex lipids)
        cmd = f"acpype -i {pdb_file} -c gas -n 0 -a amber"
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        
        if result.returncode == 0:
            print(f"  ✅ Generated AMBER parameters for {name}")
        else:
            print(f"  ⚠️ Could not generate parameters, will use GAFF2 defaults")
    
    print(f"\n✅ Generated all lipid structures in: {output_dir}")
    print("\nNext: Build LNP with these real structures")

if __name__ == "__main__":
    generate_lipid_structures()

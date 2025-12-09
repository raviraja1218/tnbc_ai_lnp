#!/bin/bash
python Backward/backward.py \
  -f ../phase_1_md_simulations/data/cg/lnp_initial_cg.gro \
  -o ../phase_1_md_simulations/data/backmap/lnp_atomistic.pdb \
  -to charmm36

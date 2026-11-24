# Sourced by the job scripts: puts conda-forge's ipopt on PATH (PyPSA-USA's cluster_resources step calls it
# through Pyomo; its uv environment doesn't provide the executable). Creates the env on first use.
IPOPT_ENV=/home/groups/ramr/sbobick/ercot-system-planning/pypsa-usa/.micromamba/envs/ipopt
if [ ! -x $IPOPT_ENV/bin/ipopt ]; then
    MAMBA_ROOT_PREFIX=/home/groups/ramr/sbobick/ercot-system-planning/pypsa-usa/.micromamba CONDA_PKGS_DIRS=$SCRATCH/.cache/conda-pkgs \
        /home/groups/ramr/sbobick/ercot-system-planning/pypsa-usa/.micromamba/bin/micromamba create -y -q -p $IPOPT_ENV -c conda-forge ipopt
fi
export PATH=$PATH:$IPOPT_ENV/bin
ipopt --version | head -1

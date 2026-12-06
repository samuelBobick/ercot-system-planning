# Sourced by the job scripts: puts conda-forge's ipopt on PATH (PyPSA-USA's cluster_resources step calls it
# through Pyomo; its uv environment doesn't provide the executable). Creates the env on first use.
MAMBA_ROOT="$PWD/pypsa-usa/.micromamba"   # sourced from the repo root
IPOPT_ENV=$MAMBA_ROOT/envs/ipopt
if [ ! -x $IPOPT_ENV/bin/ipopt ]; then
    MAMBA_ROOT_PREFIX=$MAMBA_ROOT CONDA_PKGS_DIRS=$SCRATCH/.cache/conda-pkgs \
        $MAMBA_ROOT/bin/micromamba create -y -q -p $IPOPT_ENV -c conda-forge ipopt
fi
export PATH=$PATH:$IPOPT_ENV/bin
ipopt --version | head -1

# Neighbor Lens

An interactive companion to Reimer, Do and Green's *Chemical space separation: Scaffold and UMAP splits are closer to random than we think* (ChemRxiv v1, 2026). The paper motivates directly measuring train–test similarity. This companion asks how an all-pairs average relates to nearest-training exposure when unrelated training items are added.

Explore 384 authored binary-feature cases, inspect every exact Tanimoto similarity, follow matched training-size trajectories, inspect minimal training-deletion certificates, filter the cohort and export complete case JSON or filtered CSV. The website displays saved results; it does not train molecular models or run the source splitters.

Default case 319 is a designed illustration: four tests each have an identical training fingerprint, while 28 unrelated training items lower all-pairs CSO to 1/32. Maximum and mean-nearest similarity remain 1. At τ = 3/4, deleting the four anchors retains 28/32 training items and satisfies the chosen feature-similarity limit. Distinct item identities with identical features are intentional, not evidence of duplicate molecules in the paper.

## Reproduce

Requires Python 3.12+ standard library. No package installation, model download or external API is needed.

```sh
python3 code/run_study.py
python3 code/check_study.py
python3 build.py
python3 -m http.server --directory website
```

The runner verifies the sealed input/protocol hashes before scoring. `study/protocol.json` contains the prospective question, full factor grid, controls and limits. `analysis/protocol-seal.json` records the pre-scoring seal. Complete exact output is `results/study.json`; checker output is `results/validation.json`. Re-running the checker updates its runtime field. Compare raw output bytes against the replay hash.

Read [FINDINGS.md](FINDINGS.md), [SOURCES.md](SOURCES.md), [QUALITY.md](QUALITY.md) and [NOTICE.md](NOTICE.md) for interpretation, source boundaries and validation limits. No affiliation, endorsement or research opening is implied. The complete source paper and acquired upstream repository files are excluded from this release.

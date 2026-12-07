# Findings from the authored cohort

The experiment has 384 cases: four training sizes (4,8,16,32), three test sizes (4,8,16), four near-test fractions (0,¼,½,1), four shared-bit counts (1–4) and two anchor allocations. Every fingerprint has four bits. Four disjoint anchors are fixed; added training items are disjoint decoys. Test geometry is fixed up to a bijective private-feature relabeling across matched training-size cases.

The exact all-pairs CSO is `(near_fraction × k/(8−k))/training_size`. The mean nearest similarity is `near_fraction × k/(8−k)`. Consequently adding unrelated decoys lowers the former while preserving the latter. This is a direct consequence of two different summaries and is not a claim that the source authors promised a nearest-neighbor certificate from an average.

Across 1,152 case/threshold receipts and 3,456 case/threshold/budget contexts,3,006 contexts meet their selected average budget, while 972 of these still contain at least one test item above the separate nearest-similarity threshold. There are 432 exposed threshold receipts and 36 infeasible deletions. The thresholds are¼,½,¾; average budgets are 1/32,1/16,1/8. All cases and all cutoffs were specified before scoring. These counts describe an intentionally constructed cohort, not a chemical benchmark rate.

For default case 319, average CSO is 1/32, nearest mean/max is 1, and exposure is 4/4 at τ = 3/4. Matched cases 31,127,223,319 have training sizes 4,8,16,32 and CSO 1/4,1/8,1/16,1/32, while nearest mean/max stays 1. Training-only deletion of all four matching anchors certifies 28/32 retained items in 319. The n=4 case becomes infeasible because no training remains.

The minimal deletion follows a simple necessity argument: with fixed tests and training-only deletion, every training endpoint of an edge above τ must be removed. Removing precisely these endpoints is sufficient if nonempty training remains. The checker exhausts all 16 anchor-removal subsets for each receipt; unrelated decoy deletion cannot repair a violating edge.

No molecules, labels, model predictions or named splitter outputs are generated. Fingerprint identity does not establish molecular identity, nearest similarity does not establish predictive difficulty, and deletion can remove useful training data. No novelty, empirical generalization or universal superiority of one summary is claimed. Representation, thresholds and admissible interventions define the meaning of the certificate.

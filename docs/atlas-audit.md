# Anatomical scope and exclusion decisions · 31 December 2026

**No atlas enters either experiment.** Profiles are synthetic and the search mask selects the same lateral columns at both visits. The atlas names below document a historical ambiguity that motivated the clean implementation. Archive observations cannot be reproduced from this repository alone. The following file identifiers refer to compressed bytes. They do not authenticate the provenance of a particular atlas release.

| Historical file | Observed value and meaning | Decision |
|---|---|---|
| brodmann.nii.gz | The two embedded AFNI lookup tables agreed. In this specific copy 104 and 105 denoted left BA21 and BA36. Left BA44 and BA45 were 121 and 119. | Exclude numeric choices. A different file may assign different numbers. |
| BAlr_orig.nii.gz | Identity, table, version, spatial frame and overlay are unconfirmed. | Exclude until independently verified. |
| harvard_oxford_cortmaxprob-thr0-1mm.nii.gz | The standard cortical maximum-probability convention maps 27 to XML index 26, Subcallosal Cortex. | Exclude from hippocampal measurement. A future study of that region needs its own subcortical validation. |

- Brodmann SHA-256 — ce47b8b2644acdc2c60d477759fa65f55417afc26d5323df7e2102fb4fc472c1
- Harvard–Oxford SHA-256 — 723e2860fbeaff99342d5d3295bdbb1fabc0e752680255131f97e40a8e5dc0d5

See the [FSL atlas conventions](https://fsl.fmrib.ox.ac.uk/fsl/docs/other/datasets.html), [cortical XML](https://git.fmrib.ox.ac.uk/fsl/data_atlases/-/blob/fsl-4_0_2/HarvardOxford-Cortical.xml) and [FreeSurfer parcellation reference](https://surfer.nmr.mgh.harvard.edu/fswiki/CorticalParcellation).

## Future adapter

Retain lh.parsopercularis and lh.parstriangularis as separate left Desikan–Killiany anatomical proxies. The [name guard](../bcip/geometry.py) rejects numeric IDs and unsupported sides. A name match alone never validates the underlying spatial data. Before using images, document the atlas release, coordinate conventions and transforms, then inspect overlays for both visits. Preserve uncertain or missing assignments in quality reports. The [protocol](protocol.md) describes the exclusion rim and correspondence plan.

The public code estimates no language function, segmentations or individual Brodmann boundaries. An independent anatomical review and scan–rescan measurement are pending.

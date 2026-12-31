# What BCIP means in this repository

## The starting idea

The 2024 thesis, section 4.5.3, describes comparing aligned point clouds in both directions. Points near the opposite cloud enter the overlap. Remaining sites are unique to a visit. Nearby intersection points are grouped and replaced by centroids. Exact radii, linkage, tie handling and what ultimately reaches a classifier are unresolved. A reproduction of a trained model is outside this project.

The public implementation is new. It separates two questions that a single score could obscure.

1. Can an overlap-only record tell which visit lost thickness?
2. Can a fixed number of ordered measurements preserve the location of that loss?

## Unsigned overlap control

For the specific 1 mm lateral lattice, find outer endpoints within 0.125 mm in both directions. The nearest point within that radius, if one exists, must occupy the same column because every other column is at least 1 mm away. This shortcut depends on the lattice and the radius. It is not a general nearest-neighbour procedure.

~~~text
for each square tile in x-major order
    collect both outer coordinates of every pair with distance <= 0.125 mm
    if any endpoints matched, emit their 3D arithmetic centroid
~~~

This operational choice partitions space by tiles. A tile has side 8, 4 or 2 mm. No linkage inference or cluster growth is performed. Each nonempty tile contributes one float32 triple. An empty tile contributes nothing. There is no tile identifier. A little-endian 8-byte header contains INT1 and an unsigned 32-bit centroid count. An empty match set therefore occupies 8 bytes. The [symmetry check](../results/symmetry.csv) reverses visits before encoding. A deterministic prediction from identical bytes must be the same in both orders.

This result applies to the intersection-only ablation. Keeping visit-specific unique points or supplying another reference changes the representation. We do not rank the unsigned record as a failed signed detector.

## Directed candidate and comparators

Both synthetic visits contain a single contiguous band between two interfaces in each selected column. Measurement fails if a phase is absent, reappears after a transition or is non-finite. Interface coordinates are in millimetres. An ideal correspondence pairs equal lateral indices. The inner anchors must agree within 1e-8 mm. This rejects unaligned pairs. There is no registration estimator or independent rescaling.

~~~text
for each common site
    p = inner anchor in the shared frame
    t0, t1 = distances from inner to outer endpoints at each visit
    record = (p.x, p.y, p.z, t0, t1)
for each tile
    directed = site with greatest abs(t1 - t0)
    break ties by distance to tile centre, then by (x,y)
store the ordered widths at each chosen anchor
~~~

This change-aware selector is a candidate extension inspired by BCIP. It does not need the unsigned centroid stream. Tile mean averages all five fields. Regular uses tile centres with lexicographic ties. Random uses a seeded permutation without replacement. Global top sorts by absolute change across the entire field, then by (x,y). Full stores every record. The selected sites can vary with both visits. The comparison measures what survives encoding, with the costs of access to the full input shared by all methods.

All signed streams use the same little-endian layout. BCP1 is followed by a uint32 count and that many five-float32 records. The record order fixes visit order. Delta is derived, so no additional bits for the sign are omitted. No mask, index list, target, case name or other stream is available to the decoder. Records and counts occupy 8 + 20K bytes. This budget does not include computing the original field. Use [the codec](../bcip/codec.py) for exact tie and payload rules.

## Decoding and evidence

The decoder retains sites where t0 − t1 reaches the loss threshold and computes a centroid weighted by t0 − t1. No qualifying site produces an absent detection. A distant detection has an error but does not count as a miss. The follow-up alters only the threshold while retaining the same byte stream.

| Claim | Evidence | Limitation |
|---|---|---|
| A common mask can admit different measured shapes | [Geometry tests](../tests/test_geometry.py) | Ideal columns with known phase order |
| Equal Dice can hide different centres | [Two voxel families](../results/controls.csv) | Scalar overlap summaries only |
| Reversal loses sign in a symmetric encoder | [108 byte comparisons](../results/symmetry.csv) | No unmatched or visit-specific attributes |
| Clean localization can fail under a small error | [Pilot rows](../results/phantoms.csv) | One-sided perturbations |
| A threshold change can replace all weak hits | [Paired switches](../results/thresholds.csv) | One additional geometry and two strengths |
| Distinct latent causes can give identical input | [Identifiability control](../results/ambiguity.csv) | Constructed equality of apparent boundaries |

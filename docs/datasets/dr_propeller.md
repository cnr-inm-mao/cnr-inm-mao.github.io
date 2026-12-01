# Ship Propeller Dataset

## Overview

Benchmark for **design-space dimensionality reduction** in hydrodynamic shape optimization, based on a six-blade, right-handed cruise-ship propeller. The dataset combines parametric geometry, pressure fields, and integrated hydrodynamic quantities.

**DOI**: [10.5281/zenodo.20207996](https://doi.org/10.5281/zenodo.20207996)  
**Authors**: Andrea Serani and Stefano Gaggero  
**License**: CC BY 4.0  
**Download**: [Zenodo dataset (961 MB)](https://zenodo.org/records/20207996)

---

## Dataset Description

- **Total configurations**: 16,385 (one baseline and 16,384 Sobol samples)
- **Valid simulations**: 16,306
- **Invalid simulations**: 79
- **Dataset matrix**: 7,805 × 16,385

The B-spline parametric model represents radial and chordwise blade features. The skew distribution remains fixed.

---

## Data Structure

### Geometry (D)

- Blade surface represented by 1,326 grid nodes
- Flattened Cartesian coordinate vectors

### Design Variables (U)

- 74 parametrization parameters, including 38 active design variables
- Fixed parameters retained to preserve the full model definition

### Physics Fields

Pressure coefficients at 1,250 panel centers for each of three equivalent operating conditions: nominal, loaded (90° wake position), and unloaded (270° wake position).

### Integrated Quantities

At the nominal operating condition: thrust coefficient, efficiency, and tip-vortex intensity.

---

## Simulation Setup and Data Quality

The hydrodynamic data were obtained with a low-fidelity boundary element method (BEM). Invalid or nonphysical scalar outputs may be represented by NaN. Configurations with incomplete physical information can still be useful for geometry-only dimensionality reduction.

---

## Use Cases

- Geometry-based and physics-informed dimensionality reduction
- Design-space exploration and surrogate modeling
- Propeller shape optimization benchmarks

---

## Related Publications

- Serani et al. (2025), *Extending parametric model embedding with physical information for design-space dimensionality reduction in shape optimization*. Engineering with Computers. [DOI](https://doi.org/10.1007/s00366-025-02211-2)
- Gaggero and Serani (2026), *Physics-informed dimensionality reduction for propeller shape optimization*. Applied Ocean Research, 166, 104932.

See the [Zenodo record](https://zenodo.org/records/20207996) for the complete metadata and recommended citation.

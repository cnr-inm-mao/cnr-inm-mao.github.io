# HullProd

<div style="text-align:left; margin-bottom:1rem;">
  <a href="https://github.com/cnr-inm-mao/hullprod">
    <img src="https://raw.githubusercontent.com/cnr-inm-mao/hullprod/main/assets/logos/hullprod-logo-horizontal.png" alt="HullProd logo" width="240" style="max-width:100%; height:auto;">
  </a>
</div>

## Overview

HullProd is an open-source Python tool for **geometry-based producibility screening of ship hull surfaces** during early-stage design. It characterizes the intensity, sign, and surface-area distribution of double curvature, supporting the assessment of hull-form alternatives before detailed production planning.

---

## Key Features

- direct evaluation of native CAD geometry (IGES and STEP)
- support for triangulated surfaces (STL, OBJ, and PLY)
- seven global metrics describing curvature intensity and the relative extent of curvature classes
- distributed curvature fields, visual maps, and static HTML reports
- explicit tracking of numerical validity and geometry representation
- command-line interface and Python API

Native CAD evaluation is preferred when the original BRep geometry is available. Mesh-based results depend on the supplied geometric discretization.

---

## Scientific Scope

HullProd provides geometric indicators for early-stage design screening. It does not predict fabrication cost or shipyard-specific production performance, and does not combine the indicators into a universal producibility score.

---

## Installation

```bash
pip install hullprod
```

---

## Resources

- 🔗 [GitHub Repository](https://github.com/cnr-inm-mao/hullprod)
- 📖 [Theory, implementation and user manual (PDF)](https://raw.githubusercontent.com/cnr-inm-mao/hullprod/v1.1.0/docs/manual/HullProd_Manual.pdf)
- 📦 [PyPI](https://pypi.org/project/hullprod/)
- 📄 [Zenodo software archive](https://doi.org/10.5281/zenodo.22287356)
- [Software releases](https://github.com/cnr-inm-mao/hullprod/releases)

---

## Citation

Serani, A., and Maki, K. J. (2026). *Geometry-Based Metrics for Early-Stage Hull-Form Producibility Screening*. arXiv:2609.27544. [Preprint](https://arxiv.org/abs/2609.27544) · [DOI](https://doi.org/10.48550/arXiv.2609.27544).

For reproducibility, please also record the version of HullProd used.

---

## Funding

Development was supported by the U.S. Office of Naval Research (ONR), under Grant No. N00014-26-1-2164, as part of the [BEAM project](../projects/beam.md) (*Bayesian Exploration and Optimization for Hull-form Architecture and Producibility Modeling*).

The views and conclusions expressed in the software and its documentation are those of the authors and do not necessarily reflect the views of the Office of Naval Research.

---

## Development Status

- publicly available and versioned
- distributed under the BSD-3-Clause license
- supports native CAD and mesh-based assessment workflows

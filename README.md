# Jira Research Dataset

## Overview

This dataset is a filtered subset of *The Public Jira Dataset*, Version 7, released on June 23, 2025.

It is made publicly available to support research reproducibility.

## Original Dataset and Attribution

Full credit for the collection and publication of the original dataset goes to its original authors.

- **Original dataset:** The Public Jira Dataset
- **Authors:** Lloyd Montgomery, Clara Lüders, and Walid Maalej
- **Version:** June 23, 2025 | Version v7
- **DOI:** https://doi.org/10.5281/zenodo.15719919

## Modifications

The original dataset was filtered at the repository and project levels. Potential security issues were identified through keyword-based queries applied to the original database. The keywords, queries, and filtering criteria used throughout the selection process are documented in Queries.md.

Only projects containing at least 20 security candidate issues within the four selected repositories were retained. These candidates represent potentially security-related issues identified through keyword matching rather than confirmed security issues.

All issues belonging to the selected projects were retained, including those that did not match the security-related keywords. No intentional modifications were made to the contents of the retained issue documents.

| Repository | Projects | Issues |
|---|---:|---:|
| Apache | 192 | 892,400 |
| RedHat | 110 | 322,458 |
| Jira | 22 | 271,942 |
| Spring | 25 | 58,990 |
| **Total** | **349** | **1,545,790** |

## License



## Disclaimer

This dataset is an independently prepared subset of the original dataset. Its publication does not imply endorsement, sponsorship, or affiliation with the original authors.

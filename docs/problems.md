# Problems discovered

Every finding records symptom, root cause, impact, fix and re-audit result.

| ID | Severity | Finding | Root cause | Fix | Re-audit |
|---|---|---|---|---|---|
| P1-001 | P1 | Empty repository required an initial commit on `main` before another branch could be created. | GitHub cannot create a branch without an existing commit/ref. | Created one bootstrap commit, created `perez` immediately, and restricted implementation work to `perez`. | Branch creation verified; final merge pending. |

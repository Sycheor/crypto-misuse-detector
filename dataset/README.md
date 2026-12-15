# Dataset

51 files for rules R1–R10.

| | insecure | secure | requires_context | total |
| --- | --- | --- | --- | --- |
| dev | 11 | 10 | 5 | 26 |
| heldout | 10 | 10 | 5 | 25 |

Every rule has an insecure sample and a secure sample in both dev and heldout, and a `requires_context` sample in one split.

## Layout

```
samples/<split>/<label>/<id>_<scenario>.py
labels.json
```

- **dev:** used while building and testing rules.
- **heldout:** for the final evaluation.

## Labels (`labels.json`)

| Field | Meaning |
| --- | --- |
| `id` | Sample ID |
| `file` | Path from `dataset/` |
| `split` | `dev` or `heldout` |
| `family` | Scenario the sample belongs to. A family never appears in both splits. |
| `rule_id`, `category` | The rule the sample is about |
| `label` | `insecure`, `secure` or `requires_context` |
| `evidence_lines` | Lines where the misuse is (empty for secure samples) |
| `rationale` | Why it has this label |
| `reviewer_decision` | `pending` until checked, then `accepted` or `changed` |

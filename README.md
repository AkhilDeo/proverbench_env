# ProverBench

### Overview
- **Environment ID**: `ProverBench`
- **Short description**: Theorem proving environment for DeepSeek ProverBench problems using Lean 4 verification
- **Tags**: theorem-proving, lean4, prover-bench, mathematics, eval

### Datasets
- **Primary dataset(s)**: DeepSeek ProverBench - 325 mathematical problems across 10 domains
- **Source links**: [https://huggingface.co/datasets/deepseek-ai/DeepSeek-ProverBench](https://huggingface.co/datasets/deepseek-ai/DeepSeek-ProverBench)
- **Split sizes**: Configurable filtering by mathematical area, problem count

### Task
- **Type**: single-turn
- **Parser**: Custom Lean 4 code block extractor (```lean4 or ```lean)
- **Rubric overview**: Binary verification (1.0/0.0) via kimina-lean-server compilation

### Prerequisites
- **Docker**: Required for kimina-lean-server (default) OR
- **Local Setup**: kimina-lean-server installed locally (set `use_docker=false`)

### Quickstart
Run an evaluation with default settings:

```bash
uv run vf-eval ProverBench
```

Configure model, sampling, and filtering:

```bash
uv run vf-eval ProverBench \
  -m gpt-4o-mini \
  -n 20 -r 1 -t 4096 -T 0.7 \
  -a '{"areas": ["Number Theory", "Linear Algebra"], "max_examples": 10}'
```

### Environment Arguments

| Arg | Type | Default | Description |
| --- | ---- | ------- | ----------- |
| `cache_path` | str | `~/.cache/verifiers/environments/proverbench` | Local cache for ProverBench dataset |
| `areas` | list | `None` | Filter by mathematical areas, e.g., `["Number Theory", "Calculus"]` |
| `max_examples` | int | `-1` | Limit dataset size (-1 for all) |
| `server_port` | int | `8000` | Port for kimina-lean-server |
| `server_memory` | str | `"4g"` | Memory limit for kimina-lean-server |
| `use_docker` | bool | `True` | Use Docker for kimina-lean-server (vs local install) |

### Available Filters
**Mathematical Areas**:
- `AIME` (15 problems) - Competition problems from AIME 2024 & 2025
- `Number Theory` (40 problems)
- `Elementary Algebra` (30 problems) 
- `Linear Algebra` (50 problems)
- `Abstract Algebra` (40 problems)
- `Calculus` (90 problems)
- `Real Analysis` (30 problems)
- `Complex Analysis` (10 problems)
- `Functional Analysis` (10 problems)
- `Probability` (10 problems)

### Metrics

| Metric | Meaning |
| ------ | ------- |
| `reward` | 1.0 if proof compiles successfully, 0.0 otherwise |
| `verification_success` | Boolean compilation success |
| `parse_success` | Boolean code block extraction success |
| `error` | Compilation error message if failed |
| `compilation_output` | Full compiler output for debugging |

### Setup Notes
- First run automatically downloads ProverBench dataset from HuggingFace
- kimina-lean-server starts automatically via Docker
- Requires internet connection for initial setup
- Each problem includes informal statement and formal Lean 4 theorem
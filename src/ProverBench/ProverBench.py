from typing import Optional, Any, Dict, List

import verifiers as vf
from datasets import Dataset

from .dataset import ProverBenchDataset
from .parser import ProverBenchParser
from .lean_verifier import LeanVerifier


def load_environment(
    cache_path: Optional[str] = None,
    areas: Optional[List[str]] = None,
    max_examples: int = -1,
    **kwargs
) -> vf.Environment:
    # Initialize dataset
    dataset = ProverBenchDataset(cache_path=cache_path)
    
    if not dataset.setup():
        raise RuntimeError("Failed to setup ProverBench dataset")
    
    # Load and filter problems
    if max_examples == -1:
        problems = dataset.filter_problems(areas=areas)
    else:
        problems = dataset.filter_problems(
            areas=areas, 
            max_count=max_examples
        )
    
    if not problems:
        raise ValueError("No problems found with given filters")
    
    # Build HF-style dataset for verifiers
    records: List[Dict[str, Any]] = []
    for problem in problems:
        problem_name = problem["problem_name"]
        area = problem["area"]
        header = problem["header"]
        formal_statement = problem["formal_statement"]

        # For LLM generation: only provide the formal statement
        # The header + LLM generation will be sent to verification server
        question = (
            "Complete the following Lean 4 theorem by providing a proof:\n\n"
            f"```lean4\n{formal_statement}\n```"
        )

        info: Dict[str, Any] = {
            "problem_name": problem_name,
            "area": area,
            "header": header,
            "formal_statement": formal_statement,
        }

        records.append(
            {
                "question": question,
                "answer": "",  # No reference answer for ProverBench
                "info": info,
            }
        )

    hf_dataset = Dataset.from_list(records)

    # Initialize verifier
    verifier = LeanVerifier(data_path=cache_path)
    
    # Basic global instructions for the model
    system_prompt = """You are a Lean 4 theorem proving assistant.

You will be shown Lean 4 theorems that need to be completed with a proof.
Your task is to provide a complete Lean 4 proof for the theorem.

Important:
- Do NOT use `sorry`, `admit`, or any other placeholder that leaves the proof incomplete.
- Return your final answer as Lean 4 code inside a single ```lean4 code block.
- The code you return should be valid Lean 4 and type-check.
- Focus only on the proof body - do not repeat the theorem statement."""
    
    # Create parser
    parser = ProverBenchParser()

    # Reward functions
    def parse_success(parser: vf.Parser, completion, **_: Any) -> float:
        proof = parser.parse_answer(completion)
        return 1.0 if proof is not None else 0.0

    def verification_success(
        parser: vf.Parser,
        completion,
        info: Dict[str, Any] | None = None,
        state: Dict[str, Any] | None = None,
        **_: Any,
    ) -> float:
        if info is None:
            return 0.0

        proof_body = parser.parse_answer(completion)
        if proof_body is None:
            if state is not None:
                state.setdefault("info", {})["parse_success"] = False
            return 0.0

        header = info.get("header", "")
        formal_statement = info.get("formal_statement", "")
        if not header or not formal_statement:
            if state is not None:
                state.setdefault("info", {})["error"] = "Missing header or formal_statement"
            return 0.0

        # Verify using header + formal_statement + proof_body
        # (remember: only formal_statement was sent to LLM, but we need header + proof for server)
        verification_result = verifier.verify_prover_bench_solution(
            header=header,
            formal_statement=formal_statement,
            proof_body=proof_body,
        )

        success = verification_result.get("success", False)
        if state is not None:
            info_state = state.setdefault("info", {})
            info_state["verification_success"] = success
            info_state["error"] = verification_result.get("error")
            info_state["compilation_output"] = verification_result.get("compilation_output")
            info_state["proof_body"] = proof_body

        return 1.0 if success else 0.0

    rubric = vf.Rubric(
        funcs=[parse_success, verification_success],
        weights=[0.0, 1.0],
        parser=parser,
    )
    
    env_args: Dict[str, Any] = {
        "cache_path": str(cache_path) if cache_path is not None else None,
        "areas": areas,
        "max_examples": max_examples,
    }
    
    return vf.SingleTurnEnv(
        dataset=hf_dataset,
        system_prompt=system_prompt,
        parser=parser,
        rubric=rubric,
        env_id="ProverBench",
        env_args=env_args,
        **kwargs
    )
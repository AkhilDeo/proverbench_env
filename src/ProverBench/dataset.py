from pathlib import Path
from typing import Dict, List, Any, Optional
from datasets import load_dataset
import os

__all__ = ["ProverBenchDataset"]


class ProverBenchDataset:
    DATASET_NAME = "deepseek-ai/DeepSeek-ProverBench"
    DEFAULT_CACHE_PATH = "~/.cache/verifiers/environments/proverbench"
    
    # Mathematical areas available in the dataset
    AVAILABLE_AREAS = [
        "AIME",
        "Number Theory",
        "Elementary Algebra", 
        "Linear Algebra",
        "Abstract Algebra",
        "Calculus",
        "Real Analysis",
        "Complex Analysis",
        "Functional Analysis",
        "Probability"
    ]
    
    def __init__(self, cache_path: Optional[str] = None):
        self.cache_path = Path(cache_path or self.DEFAULT_CACHE_PATH).expanduser()
        self.cache_path.mkdir(parents=True, exist_ok=True)
        self._dataset = None
        self._problems = None
    
    def setup(self) -> bool:
        """Setup and load the dataset from HuggingFace."""
        try:
            print(f"Loading ProverBench dataset from {self.DATASET_NAME}")
            
            # Set cache directory for datasets
            os.environ["HF_DATASETS_CACHE"] = str(self.cache_path / "hf_cache")
            
            # Load dataset from HuggingFace
            self._dataset = load_dataset(self.DATASET_NAME, trust_remote_code=True)
            
            if self._dataset is None:
                return False
                
            print(f"Successfully loaded ProverBench dataset with {len(self._dataset['train'])} problems")
            return True
            
        except Exception as e:
            print(f"Failed to setup ProverBench dataset: {e}")
            return False
    
    def load_problems(self) -> List[Dict[str, Any]]:
        """Load all problems from the dataset."""
        if self._problems is not None:
            return self._problems
        
        if not self.setup():
            raise RuntimeError("Failed to setup ProverBench dataset")
        
        problems = []
        for item in self._dataset['train']:
            # Map HuggingFace dataset fields to our internal format
            problems.append({
                "problem_name": item["name"],
                "area": item["area"],
                "header": item["header"],
                "formal_statement": item["formal_statement"],
                "informal_statement": item["header"]  # Use header as informal statement
            })
        
        self._problems = problems
        return problems
    
    def get_problem(self, problem_name: str) -> Optional[Dict[str, Any]]:
        """Get a specific problem by name."""
        problems = self.load_problems()
        for problem in problems:
            if problem["problem_name"] == problem_name:
                return problem
        return None
    
    def filter_problems(self, 
                       areas: Optional[List[str]] = None,
                       max_count: Optional[int] = None) -> List[Dict[str, Any]]:
        """Filter problems by mathematical areas and/or count limit."""
        problems = self.load_problems()
        filtered = []
        
        for problem in problems:
            # Filter by mathematical area
            if areas:
                problem_area = problem.get("area", "")
                if problem_area not in areas:
                    continue
            
            filtered.append(problem)
            
            if max_count and len(filtered) >= max_count:
                break
        
        return filtered
    
    def get_available_areas(self) -> List[str]:
        """Get list of available mathematical areas."""
        return self.AVAILABLE_AREAS.copy()
    
    def get_problem_count(self) -> int:
        """Get total number of problems."""
        return len(self.load_problems())
    
    def get_area_counts(self) -> Dict[str, int]:
        """Get count of problems per mathematical area."""
        problems = self.load_problems()
        area_counts = {}
        for problem in problems:
            area = problem.get("area", "Unknown")
            area_counts[area] = area_counts.get(area, 0) + 1
        return area_counts
from dataclasses import dataclass
from typing import Optional, List
from abc import ABC, abstractmethod

__all__ = ["CompilerBackend", "CompilerOutput"]


@dataclass
class CompilerOutput:
    """Output from a compiler run."""
    returncode: int
    stdout: Optional[str] = None
    stderr: Optional[str] = None
    timeout: bool = False
    error: Optional[str] = None
    args: Optional[List[str]] = None
    cwd: Optional[str] = None


class CompilerBackend(ABC):
    """Abstract base class for theorem prover backends."""
    
    @classmethod
    @abstractmethod
    def check(cls) -> bool:
        """Check if the backend is properly installed."""
        pass
    
    @classmethod
    @abstractmethod
    def setup(cls, data_path: str, use_cache: bool = True) -> bool:
        """Setup the backend environment."""
        pass
    
    @classmethod
    @abstractmethod
    def compile(
        cls,
        theorem_content: str,
        theorem_name: str,
        split: str,
        data_path: str,
    ) -> CompilerOutput:
        """Compile a theorem using the backend."""
        pass
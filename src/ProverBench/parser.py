import re
from typing import Optional, List

import verifiers as vf

__all__ = ["LeanCodeParser", "ProverBenchParser"]


class LeanCodeParser:
    @staticmethod
    def extract_lean_blocks(text: str) -> List[str]:
        # Find all code blocks that start with ```lean4 or ```lean
        pattern = r'```(?:lean4|lean)\s*\n(.*?)\n```'
        matches = re.findall(pattern, text, re.DOTALL)
        return [match.strip() for match in matches]
    
    @staticmethod
    def extract_last_well_formed_block(text: str) -> Optional[str]:
        blocks = LeanCodeParser.extract_lean_blocks(text)
        if not blocks:
            return None
        
        # Return the last block (as per user requirement)
        return blocks[-1]
    
    @staticmethod
    def is_complete_proof(lean_code: str) -> bool:
        # Check if the code looks like a complete proof
        # (not just 'sorry' or empty)
        if not lean_code or lean_code.strip() in ['sorry', ':= sorry']:
            return False
        
        # Must contain actual proof content
        proof_indicators = ['by', 'calc', 'exact', 'apply', 'rw', 'simp', 'intro', 'cases', 'induction']
        return any(indicator in lean_code.lower() for indicator in proof_indicators)
    
    @staticmethod
    def clean_proof_content(lean_code: str) -> str:
        # Remove common markdown artifacts and clean up the code
        lines = lean_code.split('\n')
        cleaned_lines = []
        
        for line in lines:
            # Remove leading/trailing whitespace
            cleaned = line.strip()
            # Skip empty lines at start/end but keep internal structure
            if cleaned or cleaned_lines:
                cleaned_lines.append(cleaned)
        
        # Remove trailing empty lines
        while cleaned_lines and not cleaned_lines[-1]:
            cleaned_lines.pop()
        
        return '\n'.join(cleaned_lines)
    
    @staticmethod
    def extract_proof_body(lean_code: str) -> Optional[str]:
        # Extract just the proof body (everything after :=)
        if ':=' in lean_code:
            proof_part = lean_code.split(':=', 1)[1].strip()
            return LeanCodeParser.clean_proof_content(proof_part)
        return LeanCodeParser.clean_proof_content(lean_code)
    
    @staticmethod
    def validate_lean_syntax(lean_code: str) -> bool:
        # Basic syntax validation
        if not lean_code.strip():
            return False
        
        # Check for balanced parentheses, brackets, braces
        pairs = {'(': ')', '[': ']', '{': '}'}
        stack = []
        
        for char in lean_code:
            if char in pairs:
                stack.append(pairs[char])
            elif char in pairs.values():
                if not stack or stack.pop() != char:
                    return False
        
        return len(stack) == 0
    
    @staticmethod
    def parse_model_response(response: str, max_tokens: int = 8192) -> Optional[str]:
        # Truncate response if too long
        if len(response) > max_tokens * 4:  # rough estimate for token->char ratio
            response = response[:max_tokens * 4]

        # Extract the last Lean code block
        lean_code = LeanCodeParser.extract_last_well_formed_block(response)
        if not lean_code:
            return None

        return LeanCodeParser.clean_proof_content(lean_code)


class ProverBenchParser(vf.Parser):
    def __init__(self, max_tokens: int = 8192):
        super().__init__()
        self.max_tokens = max_tokens
        self.lean_parser = LeanCodeParser()
    
    def __call__(self, response: str) -> Optional[str]:
        return self.lean_parser.parse_model_response(response, self.max_tokens)

    def parse_answer(self, completion: vf.Messages) -> Optional[str]:
        # Completion can be a list of chat messages or a raw string
        if isinstance(completion, list) and completion:
            last = completion[-1]
            content = last.get("content", "")
        else:
            content = str(completion)
        return self.lean_parser.parse_model_response(content, self.max_tokens)
import pytest
from ProverBench.parser import LeanCodeParser, ProverBenchParser


class TestLeanCodeParser:
    
    def test_extract_lean_blocks(self):
        text = """Some text
```lean4
theorem test : True := by trivial
```
More text
```lean
def foo : Nat := 42
```
Final text"""
        
        blocks = LeanCodeParser.extract_lean_blocks(text)
        assert len(blocks) == 2
        assert "theorem test : True := by trivial" in blocks[0]
        assert "def foo : Nat := 42" in blocks[1]
    
    def test_extract_last_well_formed_block(self):
        text = """
```lean4
first block
```
```lean
second block  
```
"""
        result = LeanCodeParser.extract_last_well_formed_block(text)
        assert result == "second block"
        
        # Test no blocks
        no_blocks = LeanCodeParser.extract_last_well_formed_block("no code here")
        assert no_blocks is None
    
    def test_is_complete_proof(self):
        # Complete proofs
        assert LeanCodeParser.is_complete_proof("by trivial")
        assert LeanCodeParser.is_complete_proof("exact refl")
        assert LeanCodeParser.is_complete_proof("apply some_tactic")
        
        # Incomplete proofs
        assert not LeanCodeParser.is_complete_proof("sorry")
        assert not LeanCodeParser.is_complete_proof(":= sorry")
        assert not LeanCodeParser.is_complete_proof("")
        assert not LeanCodeParser.is_complete_proof("   ")
    
    def test_clean_proof_content(self):
        messy_proof = """   
        by trivial   
        
        """
        clean = LeanCodeParser.clean_proof_content(messy_proof)
        assert clean == "by trivial"
        
        multiline_proof = """by
  apply some_tactic
  exact refl"""
        clean_multiline = LeanCodeParser.clean_proof_content(multiline_proof)
        assert "by" in clean_multiline
        assert "apply some_tactic" in clean_multiline
    
    def test_extract_proof_body(self):
        theorem_with_proof = "theorem test : True := by trivial"
        body = LeanCodeParser.extract_proof_body(theorem_with_proof)
        assert body == "by trivial"
        
        just_proof = "by trivial"
        body2 = LeanCodeParser.extract_proof_body(just_proof)
        assert body2 == "by trivial"
    
    def test_validate_lean_syntax(self):
        # Valid syntax
        assert LeanCodeParser.validate_lean_syntax("by trivial")
        assert LeanCodeParser.validate_lean_syntax("exact (foo bar)")
        assert LeanCodeParser.validate_lean_syntax("rw [lemma1, lemma2]")
        
        # Invalid syntax  
        assert not LeanCodeParser.validate_lean_syntax("")
        assert not LeanCodeParser.validate_lean_syntax("unmatched (")
        assert not LeanCodeParser.validate_lean_syntax("unmatched )")
        assert not LeanCodeParser.validate_lean_syntax("unmatched [")
        assert not LeanCodeParser.validate_lean_syntax("unmatched {")
    
    def test_parse_model_response(self):
        response = """Here's the proof:
```lean4
by simp [add_comm]
```
This completes the proof."""
        
        result = LeanCodeParser.parse_model_response(response)
        assert result == "by simp [add_comm]"
        
        # Test no code blocks
        no_code = LeanCodeParser.parse_model_response("Just text, no code")
        assert no_code is None


class TestProverBenchParser:
    
    def test_init(self):
        parser = ProverBenchParser()
        assert parser.max_tokens == 8192
        assert parser.lean_parser is not None
    
    def test_custom_max_tokens(self):
        parser = ProverBenchParser(max_tokens=4096)
        assert parser.max_tokens == 4096
    
    def test_call(self):
        parser = ProverBenchParser()
        response = """```lean4
by exact refl
```"""
        result = parser(response)
        assert result == "by exact refl"
    
    def test_parse_answer_with_list(self):
        parser = ProverBenchParser()
        completion = [
            {"role": "user", "content": "Prove this theorem"},
            {"role": "assistant", "content": "```lean4\nby trivial\n```"}
        ]
        
        result = parser.parse_answer(completion)
        assert result == "by trivial"
    
    def test_parse_answer_with_string(self):
        parser = ProverBenchParser()
        completion = "```lean4\nby simp\n```"
        
        result = parser.parse_answer(completion)
        assert result == "by simp"
    
    def test_parse_answer_empty_completion(self):
        parser = ProverBenchParser()
        
        # Empty list
        result = parser.parse_answer([])
        assert result is None
        
        # Empty string
        result2 = parser.parse_answer("")
        assert result2 is None
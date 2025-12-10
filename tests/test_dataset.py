import pytest
from unittest.mock import Mock, patch
from ProverBench.dataset import ProverBenchDataset


class TestProverBenchDataset:
    
    def test_init(self):
        dataset = ProverBenchDataset()
        assert dataset.DATASET_NAME == "deepseek-ai/DeepSeek-ProverBench"
        assert dataset.DEFAULT_CACHE_PATH == "~/.cache/verifiers/environments/proverbench"
        assert len(dataset.AVAILABLE_AREAS) == 10
        assert "AIME" in dataset.AVAILABLE_AREAS
        assert "Calculus" in dataset.AVAILABLE_AREAS
    
    def test_custom_cache_path(self):
        custom_path = "/tmp/test_cache"
        dataset = ProverBenchDataset(cache_path=custom_path)
        assert str(dataset.cache_path) == custom_path
    
    def test_get_available_areas(self):
        dataset = ProverBenchDataset()
        areas = dataset.get_available_areas()
        assert isinstance(areas, list)
        assert len(areas) == 10
        assert "Number Theory" in areas
        assert "Linear Algebra" in areas
    
    @patch('ProverBench.dataset.load_dataset')
    def test_setup_success(self, mock_load_dataset):
        mock_dataset = Mock()
        mock_dataset.__len__ = Mock(return_value=325)
        mock_load_dataset.return_value = {"train": mock_dataset}
        
        dataset = ProverBenchDataset()
        result = dataset.setup()
        
        assert result is True
        mock_load_dataset.assert_called_once_with("deepseek-ai/DeepSeek-ProverBench", trust_remote_code=True)
    
    @patch('ProverBench.dataset.load_dataset')
    def test_setup_failure(self, mock_load_dataset):
        mock_load_dataset.side_effect = Exception("Network error")
        
        dataset = ProverBenchDataset()
        result = dataset.setup()
        
        assert result is False
    
    @patch('ProverBench.dataset.load_dataset')
    def test_load_problems(self, mock_load_dataset):
        mock_train_data = [
            {
                "name": "test_problem_1",
                "area": "Number Theory", 
                "header": "Test header 1",
                "formal_statement": "theorem test1 : True := sorry"
            },
            {
                "name": "test_problem_2",
                "area": "Calculus",
                "header": "Test header 2", 
                "formal_statement": "theorem test2 : 1 = 1 := sorry"
            }
        ]
        mock_dataset = Mock()
        mock_dataset.__len__ = Mock(return_value=2)
        mock_load_dataset.return_value = {"train": mock_train_data}
        
        dataset = ProverBenchDataset()
        problems = dataset.load_problems()
        
        assert len(problems) == 2
        assert problems[0]["problem_name"] == "test_problem_1"
        assert problems[0]["area"] == "Number Theory"
        assert problems[1]["problem_name"] == "test_problem_2"
        assert problems[1]["area"] == "Calculus"
    
    @patch('ProverBench.dataset.load_dataset')
    def test_filter_problems_by_area(self, mock_load_dataset):
        mock_train_data = [
            {"name": "prob1", "area": "Number Theory", "header": "h1", "formal_statement": "s1"},
            {"name": "prob2", "area": "Calculus", "header": "h2", "formal_statement": "s2"},
            {"name": "prob3", "area": "Number Theory", "header": "h3", "formal_statement": "s3"}
        ]
        mock_dataset = Mock()
        mock_dataset.__len__ = Mock(return_value=3)
        mock_load_dataset.return_value = {"train": mock_train_data}
        
        dataset = ProverBenchDataset()
        filtered = dataset.filter_problems(areas=["Number Theory"])
        
        assert len(filtered) == 2
        assert all(p["area"] == "Number Theory" for p in filtered)
    
    @patch('ProverBench.dataset.load_dataset')
    def test_filter_problems_by_count(self, mock_load_dataset):
        mock_train_data = [
            {"name": f"prob{i}", "area": "Calculus", "header": f"h{i}", "formal_statement": f"s{i}"}
            for i in range(5)
        ]
        mock_dataset = Mock()
        mock_dataset.__len__ = Mock(return_value=5)
        mock_load_dataset.return_value = {"train": mock_train_data}
        
        dataset = ProverBenchDataset()
        filtered = dataset.filter_problems(max_count=3)
        
        assert len(filtered) == 3
    
    @patch('ProverBench.dataset.load_dataset') 
    def test_get_problem(self, mock_load_dataset):
        mock_train_data = [
            {"name": "target_prob", "area": "AIME", "header": "target header", "formal_statement": "target statement"}
        ]
        mock_dataset = Mock()
        mock_dataset.__len__ = Mock(return_value=1)
        mock_load_dataset.return_value = {"train": mock_train_data}
        
        dataset = ProverBenchDataset()
        problem = dataset.get_problem("target_prob")
        
        assert problem is not None
        assert problem["problem_name"] == "target_prob"
        assert problem["area"] == "AIME"
        
        # Test non-existent problem
        none_problem = dataset.get_problem("nonexistent")
        assert none_problem is None
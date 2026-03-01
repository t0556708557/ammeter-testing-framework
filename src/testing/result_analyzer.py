from statistics import mean, median, stdev
from typing import List, Dict
from src.utils.logger import TestLogger

class ResultAnalyzer:

    @staticmethod
    def analyze(data: List[float], test_name: str = "result_analysis", logger: TestLogger = None) -> Dict[str, float]:
        """
        Analyze a list of measurements and return statistics.
        Handles None values gracefully and logs all steps.
        """
        if logger is None:
            logger = TestLogger(test_name)
        
        if not data:
            logger.error("No data provided for analysis")
            raise ValueError("No data to analyze")

        # Filter out failed measurements (None)
        clean_data = [x for x in data if x is not None]
        num_failed = len(data) - len(clean_data)
        if num_failed > 0:
            logger.warning(f"{num_failed} measurements were None and ignored in analysis")

        if not clean_data:
            logger.error("All measurements failed, nothing to analyze")
            raise ValueError("All measurements are invalid")

        try:
            analysis = {
                "mean": mean(clean_data),
                "median": median(clean_data),
                "std": stdev(clean_data) if len(clean_data) > 1 else 0.0,
                "min": min(clean_data),
                "max": max(clean_data)
            }
            logger.info(f"Analysis completed: {analysis}")
        except Exception as e:
            logger.error(f"Error during analysis: {e}")
            raise

        return analysis
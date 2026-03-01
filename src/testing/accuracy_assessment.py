from statistics import mean, stdev
from typing import List, Dict
from src.utils.logger import TestLogger


class AccuracyAssessor:

    @staticmethod
    def compare(
        ammeter_results: Dict[str, List[float]],
        logger: TestLogger
    ) -> Dict[str, Dict[str, float]]:

        logger.info("Starting accuracy comparison")

        assessment = {}

        for ammeter, data in ammeter_results.items():
            clean_data = [x for x in data if x is not None]

            if not clean_data:
                logger.warning(f"No valid data for {ammeter}")
                continue

            assessment[ammeter] = {
                "mean": mean(clean_data),
                "std": stdev(clean_data) if len(clean_data) > 1 else 0.0,
                "min": min(clean_data),
                "max": max(clean_data),
            }

        logger.info("Accuracy comparison completed")
        return assessment

    @staticmethod
    def relative_accuracy(
        assessment: Dict[str, Dict[str, float]],
        logger: TestLogger
    ) -> Dict[str, float]:

        logger.info("Calculating relative accuracy")

        overall_mean = mean(v["mean"] for v in assessment.values()) if assessment else 0.0

        return {
            ammeter: abs(stats["mean"] - overall_mean) / overall_mean
            if overall_mean else 0.0
            for ammeter, stats in assessment.items()
        }
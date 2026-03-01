import os
import json
from typing import Dict
from datetime import datetime

class PerformanceEvaluator:
    """
    Evaluates performance consistency of ammeters
    based on statistical assessment.
    """

    @staticmethod
    def evaluate(
        assessment: Dict[str, Dict[str, float]],
        logger,
        std_threshold: float = 0.1
    ) -> Dict[str, Dict[str, float]]:

        logger.info("Starting performance consistency evaluation")

        results = {}

        for ammeter, stats in assessment.items():
            mean_val = stats["mean"]
            std_val = stats["std"]

            coeff_var = (std_val / mean_val) if mean_val else 0.0
            is_stable = coeff_var <= std_threshold

            results[ammeter] = {
                "coefficient_of_variation": coeff_var,
                "is_stable": is_stable
            }

            logger.debug(
                f"{ammeter}: CV={coeff_var:.4f}, Stable={is_stable}"
            )

        logger.info("Performance consistency evaluation completed")

        save_dir = "results/performance"
        os.makedirs(save_dir, exist_ok=True) 

        file_path = os.path.join(save_dir, "performance_results.json")
        with open(file_path, "w") as f:
            json.dump(results, f, indent=4)

        # hourly summary log (aggregates multiple runs within the same hour)
        hour_str = datetime.now().strftime("%H")
        hourly_file = os.path.join(save_dir, f"performance_{hour_str}.log")
        with open(hourly_file, "a") as lf:
            lf.write(f"{datetime.now().isoformat()} - {results}\n")

        # also create a unique log file for this exact run so nothing is overwritten
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_file = os.path.join(save_dir, f"performance_{ts}.log")
        with open(unique_file, "w") as uf:
            uf.write(f"{datetime.now().isoformat()} - {results}\n")

        logger.info(f"Performance results saved at {file_path}")
        logger.info(f"Hourly performance log updated: {hourly_file}")
        logger.info(f"Individual run log created: {unique_file}")

        return results
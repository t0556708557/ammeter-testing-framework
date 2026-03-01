import pytest
from src.testing.sampling_engine import SamplingEngine
from src.testing.result_analyzer import ResultAnalyzer
from src.testing.result_manager import ResultManager
from src.testing.accuracy_assessment import AccuracyAssessor
from src.utils.config import load_config
from src.utils.logger import TestLogger
from src.testing.analysis.performance_evaluator import PerformanceEvaluator
from src.testing.visualization.data_visualizer import DataVisualizer


def test_full_workflow():
    """
    Full integration test:
    Sampling -> Analysis -> Save -> Accuracy Comparison
    All logging goes to a single TestLogger file.
    """

    # Initialize logger (single file for full workflow)
    logger = TestLogger("full_workflow")
    logger.info("Starting full workflow integration test")

    # Load configuration
    config = load_config()
    logger.debug("Configuration loaded successfully")

   # Retrieve all configured ammeters
    ammeters_config = config.get("ammeters", {})
    ammeter_types = list(ammeters_config.keys()) if ammeters_config else []
    logger.info(f"Detected ammeters: {ammeter_types}")

    results_data = {}

    # 1. Sampling phase
    logger.info("Starting sampling phase")
    for ammeter in ammeter_types:
        try:
            logger.info(f"Sampling started for {ammeter}")
            engine = SamplingEngine(ammeter, logger=logger)
            data = engine.run()
            results_data[ammeter] = data
            logger.info(f"Sampling completed for {ammeter}")
        except Exception as e:
            logger.error(f"Sampling failed for {ammeter}: {e}")
            raise

    # 2. Analysis phase
    logger.info("Starting analysis phase")
    analysis_results = {}
    for ammeter, data in results_data.items():
        try:
            analysis_results[ammeter] = ResultAnalyzer.analyze(data, logger=logger)
            logger.debug(f"Analysis completed for {ammeter}")
        except Exception as e:
            logger.error(f"Analysis failed for {ammeter}: {e}")
            raise

    # 3. Save results
    logger.info("Saving results")
    manager = ResultManager(logger=logger)
    for ammeter in ammeter_types:
        try:
            file_path = manager.save(ammeter, results_data[ammeter], analysis_results[ammeter])
            logger.info(f"Results saved for {ammeter} at {file_path}")
            assert file_path is not None
        except Exception as e:
            logger.error(f"Saving results failed for {ammeter}: {e}")
            raise

    # 3.1 load history and compare to previous run (if exists)
    history = manager.load_history()
    if len(history) >= 2:
        prev = history[-2]
        curr = history[-1]
        diff = manager.compare_runs(prev, curr)
        logger.info(f"Difference from previous run: {diff}")

    # 4. Accuracy assessment
    logger.info("Starting accuracy assessment")
    try:
        assessment = AccuracyAssessor.compare(results_data, logger=logger)
        relative_accuracy = AccuracyAssessor.relative_accuracy(assessment, logger=logger)
        logger.info("Accuracy assessment completed")
    except Exception as e:
        logger.error(f"Accuracy assessment failed: {e}")
        raise

    # Bonus 1 - Performance Consistency
    performance_metrics = PerformanceEvaluator.evaluate(assessment, logger)

    # Bonus 2 - Visualization
    DataVisualizer.plot(results_data, logger)

    # 5. Assertions
    for ammeter, stats in assessment.items():
        logger.debug(f"{ammeter} stats: {stats}")
        assert stats["mean"] >= 0
        assert stats["std"] >= 0
    assert isinstance(relative_accuracy, dict)

    logger.info("Integration test finished successfully")
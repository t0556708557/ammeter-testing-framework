import time
import random
from typing import List, Optional
from src.testing.ammeter_adapter import AmmeterAdapter
from src.utils.config import CONFIG
from src.utils.logger import TestLogger

class SamplingEngine:
    """
    Engine to perform measurements from a specific ammeter.
    Sampling parameters are pulled from the global CONFIG.
    """

    def __init__(self, ammeter_type: str, 
                 num_measurements: Optional[int] = None,
                 total_duration: Optional[float] = None,
                 sampling_frequency: Optional[float] = None,
                 logger: TestLogger=None):
        """
        Initialize the sampling engine.
        If parameters are not provided, use defaults from CONFIG.
        """
        self.logger = logger or TestLogger(f"sampling_{ammeter_type}")
        self.logger.info(f"Initializing SamplingEngine for {ammeter_type}")

        try:
            # Pull configuration defaults
            config_sampling = CONFIG["testing"]["sampling"]

            self.num_measurements = num_measurements or config_sampling.get("measurements_count", 5)
            self.total_duration = total_duration or config_sampling.get("total_duration_seconds", 2)
            self.sampling_frequency = sampling_frequency or config_sampling.get("sampling_frequency_hz")
            self.error_rate = config_sampling.get("error_rate", 0.0)

            # Calculate time step
            if self.sampling_frequency:
                self.time_step = 1 / self.sampling_frequency
                self.total_duration = self.time_step * self.num_measurements
            else:
                self.time_step = self.total_duration / self.num_measurements

            # Initialize ammeter adapter
            self.ammeter = AmmeterAdapter(ammeter_type)
            self.logger.info(f"SamplingEngine initialized with {self.num_measurements} measurements, "
                             f"time step: {self.time_step:.3f}s")

        except Exception as e:
            self.logger.error(f"Failed to initialize SamplingEngine: {e}")
            raise

    def run(self) -> List[float]:
        """
        Run the measurement process and collect results.
        Returns a list of floats (current measurements).
        """
        results = []
        self.logger.info("Starting measurement run")

        for i in range(self.num_measurements):
            start_time = time.time()

            # simulate errors randomly
            if self.error_rate and random.random() < self.error_rate:
                self.logger.warning(f"Simulated failure on measurement {i+1}")
                results.append(None)
            else:
                try:
                    # Take measurement from the ammeter
                    value = self.ammeter.measure()
                    results.append(value)
                    self.logger.debug(f"Measurement {i+1}/{self.num_measurements}: {value}")

                except Exception as e:
                    self.logger.error(f"Measurement {i+1} failed: {e}")
                    results.append(None)

            # Compute remaining time for this step and sleep
            elapsed = time.time() - start_time
            sleep_time = max(0, self.time_step - elapsed)
            time.sleep(sleep_time)

        self.logger.info("Measurement run completed")
        return results
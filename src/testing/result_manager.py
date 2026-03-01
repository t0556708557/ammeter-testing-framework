import json
import os
from datetime import datetime
from typing import Dict
from src.utils.config import load_config
from src.utils.logger import TestLogger


class ResultManager:
    """
    Manages saving of test results according to configuration in YAML.
    """

    def __init__(self, config_path: str = "config/config.yaml", logger: TestLogger=None):
        """
        Initialize ResultManager using YAML configuration file.
        """
        self.logger = logger or TestLogger("ResultManager")

        try:
            # Load full configuration
            config: Dict = load_config(config_path)

            # Extract result management section
            rm_cfg = config.get("result_management", {})

            self.storage_dir = rm_cfg.get("storage_dir", "results")
            self.use_date_subfolders = rm_cfg.get("use_date_subfolders", True)
            self.use_type_subfolders = rm_cfg.get("use_type_subfolders", True)
            self.timestamp_in_filename = rm_cfg.get("timestamp_in_filename", True)

            # Ensure base directory exists
            os.makedirs(self.storage_dir, exist_ok=True)
            self.logger.info(f"ResultManager initialized, base dir: {self.storage_dir}")

        except Exception as e:
            self.logger.error(f"Failed to initialize ResultManager: {e}")
            raise

    def load_history(self, ammeter_type: str | None = None) -> list[Dict]:
        """Recursively load all result JSON files from storage.

        If *ammeter_type* is specified, only records for that type are
        returned.  Otherwise every saved run is included.
        """
        records: list[Dict] = []
        for root, _, files in os.walk(self.storage_dir):
            for fn in files:
                if fn.lower().endswith(".json"):
                    full = os.path.join(root, fn)
                    try:
                        with open(full) as fh:
                            rec = json.load(fh)
                        if ammeter_type is None or rec.get("ammeter_type") == ammeter_type:
                            records.append(rec)
                    except Exception as ex:
                        self.logger.warning(f"could not load history file {full}: {ex}")
        self.logger.info(f"loaded {len(records)} history records")
        return records

    def compare_runs(self, run_a: Dict, run_b: Dict) -> Dict[str, float]:
        """Compute absolute differences between two analysis dicts."""
        diff: Dict[str, float] = {}
        a = run_a.get("analysis", {})
        b = run_b.get("analysis", {})
        for key in ("mean", "median", "std", "min", "max"):
            diff[f"{key}_diff"] = abs(a.get(key, 0) - b.get(key, 0))
        return diff

    def save(self, ammeter_type: str, results, analysis) -> str:
        """
        Save measurement results and analysis in JSON file.
        Folder structure depends on YAML configuration.
        """
        try:
            # base path is results/statistic or configured directory
            folder_path = os.path.join(self.storage_dir, "statistic")

            # Create date-based folder if enabled
            if self.use_date_subfolders:
                date_str = datetime.now().strftime("%Y-%m-%d")
                folder_path = os.path.join(folder_path, date_str)
                os.makedirs(folder_path, exist_ok=True)

            # Create ammeter-type folder if enabled
            if self.use_type_subfolders:
                folder_path = os.path.join(folder_path, ammeter_type)
                os.makedirs(folder_path, exist_ok=True)

            # Determine filename
            if self.timestamp_in_filename:
                run_id = datetime.now().strftime("%H-%M-%S")
            else:
                run_id = "run"

            file_path = os.path.join(folder_path, f"{run_id}.json")

            # Create record
            now = datetime.now()
            record = {
                "run_id":            run_id,           
                "ammeter_type":      ammeter_type,
                "timestamp":         now.isoformat(),
                "date":              now.strftime("%Y-%m-%d"),
                "time":              now.strftime("%H:%M:%S"),
                "num_measurements":  len(results),
                "results":           results,
                "analysis":          analysis,
            }

            # Save JSON file
            with open(file_path, "w") as f:
                json.dump(record, f, indent=4)

            return file_path

        except Exception as e:
            self.logger.error(f"Failed to save results for {ammeter_type}: {e}")
            raise
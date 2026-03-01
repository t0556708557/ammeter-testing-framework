from Ammeters.client import request_current_from_ammeter
from src.utils.config import load_config


class AmmeterAdapter:
    """
    Adapter to interact with different ammeters.
    Configuration-driven: ports and commands are read from config.yaml
    """

    def __init__(self, ammeter_type: str, config_path="config/config.yaml"):
        # Load configuration
        config = load_config(config_path)
        ammeter_type = ammeter_type.lower()

        ammeters_cfg = config.get("ammeters", {})
        if ammeter_type not in ammeters_cfg:
            raise ValueError(f"Unsupported ammeter type: {ammeter_type}")

        self.port = ammeters_cfg[ammeter_type]["port"]
        self.command = ammeters_cfg[ammeter_type]["command"]

    def measure(self) -> float:
        """
        Sends the configured command to the ammeter and returns a float measurement
        """
        return request_current_from_ammeter(
            self.port,
            self.command.encode("utf-8")
        )
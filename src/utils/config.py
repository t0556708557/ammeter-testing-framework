import yaml
from typing import Dict

def load_config(config_path: str = "config/config.yaml") -> Dict:
    """
    Load the configuration file
    """
    with open(config_path, 'r') as f:
        return yaml.safe_load(f)

# Example: load once for the whole project
CONFIG = load_config()
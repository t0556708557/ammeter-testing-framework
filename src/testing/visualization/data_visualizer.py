import os
from typing import Dict, List, Optional

import matplotlib.pyplot as plt
import seaborn as sns

from src.utils.logger import TestLogger

# Apply a clean seaborn theme to all plots in this session
sns.set_theme(style="whitegrid")


class DataVisualizer:
    """
    Generates and saves measurement plots for each ammeter.

    Produces two chart types per ammeter:
        1. Line chart  – time-series of sample values (matplotlib)
        2. Distribution – histogram with KDE overlay (seaborn)
    """

    @staticmethod
    def plot(
        ammeter_results: Dict[str, List[Optional[float]]],
        logger: TestLogger,
        save_dir: str = "results/visualization",
    ) -> None:
        """
        Generate and save plots for all ammeters.

        None values in the measurement lists are excluded from plotting.
        The distribution plot requires at least 2 valid values for KDE rendering.

        Args:
            ammeter_results: Dict mapping ammeter name to its measurement list.
            logger:          Shared logger instance.
            save_dir:        Directory where plot images are saved.
        """
        logger.info("Starting data visualization")
        os.makedirs(save_dir, exist_ok=True)

        for ammeter, data in ammeter_results.items():
            # Preserve sample index for x-axis while excluding failed readings
            indices = [i for i, v in enumerate(data) if v is not None]
            values  = [data[i] for i in indices]

            if not values:
                logger.warning(f"No valid data to plot for '{ammeter}'")
                continue

            # --- Plot 1: Line chart (time-series) ---
            fig, ax = plt.subplots(figsize=(8, 4))
            ax.plot(indices, values, marker="o", linewidth=1.5, markersize=5)
            ax.set_title(f"Current Measurements – {ammeter.upper()}", fontsize=13)
            ax.set_xlabel("Sample Index")
            ax.set_ylabel("Current (A)")
            ax.grid(True, linestyle="--", alpha=0.5)
            plt.tight_layout()

            line_path = os.path.join(save_dir, f"measurement_plot_{ammeter}.png")
            plt.savefig(line_path, dpi=100)
            plt.close(fig)
            logger.debug(f"  Line plot saved {line_path}")

            # --- Plot 2: Distribution (histogram + KDE) ---
            if len(values) >= 2:
                fig, ax = plt.subplots(figsize=(8, 4))
                sns.histplot(
                    values,
                    kde=True,           # Overlay Kernel Density Estimate curve
                    ax=ax,
                    color="steelblue",
                    bins="auto",        # Let seaborn choose optimal bin count
                )
                ax.set_title(f"Distribution – {ammeter.upper()}", fontsize=13)
                ax.set_xlabel("Current (A)")
                ax.set_ylabel("Count")
                plt.tight_layout()

                dist_path = os.path.join(save_dir, f"distribution_plot_{ammeter}.png")
                plt.savefig(dist_path, dpi=100)
                plt.close(fig)
                logger.debug(f"  Distribution plot saved {dist_path}")

        logger.info("Visualization complete")
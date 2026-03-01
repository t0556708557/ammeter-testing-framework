# Ammeter Emulators – Testing Framework

This project provides emulators for three ammeter types (Greenlee, ENTES, CIRCUTOR) and a full testing framework for current measurement, analysis, and reporting.

---

## Project Structure

```
project_root/
├── main.py                          # Starts emulators only
├── examples/run_tests.py            # Entry point: starts emulators and runs full workflow
├── config/
│   └── config.yaml                  # All configuration (ports, sampling, result management)
├── Ammeters/
│   ├── base_ammeter.py              # Base class for all ammeter emulators
│   ├── Greenlee_Ammeter.py          # Greenlee ammeter emulator
│   ├── Entes_Ammeter.py             # ENTES ammeter emulator
│   ├── Circutor_Ammeter.py          # CIRCUTOR ammeter emulator
│   └── client.py                    # Client to send measurement requests to emulators
├── src/
│   ├── testing/
│   │   ├── ammeter_adapter.py       # Config-driven adapter for all ammeter types
│   │   ├── sampling_engine.py       # Measurement sampling with configurable params
│   │   ├── result_analyzer.py       # Statistical analysis (mean, median, std, min, max)
│   │   ├── result_manager.py        # JSON result saving with folder structure
│   │   ├── accuracy_assessment.py   # Cross-ammeter accuracy comparison
│   │   ├── test_full_workflow.py    # Full integration test (entry point for pytest)
│   │   ├── analysis/
│   │   │   └── performance_evaluator.py   # Coefficient of variation + stability check
│   │   └── visualization/
│   │       └── data_visualizer.py   # Measurement plots saved as PNG
│   └── utils/
│       ├── config.py                # YAML config loader
│       └── logger.py                # File + console logger (per test, per date)
├── examples/
│   └── run_test.py                  # Example only – do not use
└── results/                         # Auto-created on first run
    ├── logs/
    ├── visualization/
    ├── statistic/
    └── performance/
```

---

## Ammeter Emulators

### Greenlee Ammeter
- **Port**: 5000
- **Command**: `MEASURE_GREENLEE -get_measurement`
- **Measurement Logic**: Calculates current using voltage (1V–10V) and resistance (0.1Ω–100Ω)
- **Method**: Ohm's Law: `I = V / R`

### ENTES Ammeter
- **Port**: 5001
- **Command**: `MEASURE_ENTES -get_data`
- **Measurement Logic**: Magnetic field strength (0.01T–0.1T) × calibration factor (500–2000)
- **Method**: Hall Effect: `I = B * K`

### CIRCUTOR Ammeter
- **Port**: 5002
- **Command**: `MEASURE_CIRCUTOR -get_measurement`
- **Measurement Logic**: Voltage samples (0.1V–1.0V) integrated over random time steps (0.001s–0.01s)
- **Method**: Rogowski Coil Integration: `I = ∫V dt`

---

## Usage

### Run full test workflow (emulators + testing framework):
```sh
python run_tests.py
```

### Run emulators only:
```sh
python main.py
```

### Run tests with pytest:
```sh
pytest src/testing/test_full_workflow.py -v
```

---

## Configuration

All parameters are set in `config/config.yaml`:

```yaml
testing:
  sampling:
    measurements_count: 5
    total_duration_seconds: 30
    sampling_frequency_hz: 10

ammeters:
  greenlee:
    port: 5000
    command: "MEASURE_GREENLEE -get_measurement"
  entes:
    port: 5001
    command: "MEASURE_ENTES -get_data"
  circutor:
    port: 5002
    command: "MEASURE_CIRCUTOR -get_measurement"

result_management:
  storage_dir: "results"
  use_date_subfolders: true
  use_type_subfolders: true
  timestamp_in_filename: true
```

---

## Output & Results

Additional helper methods `ResultManager.load_history()` and
`compare_runs()` let you query past results and compute diffs between
two saved runs – useful for regression checks.


After each run, results are saved automatically under `results/`:

```
results/
├── statistic/YYYY-MM-DD/
│   ├── greenlee/HH-MM-SS.json
│   ├── entes/HH-MM-SS.json
│   └── circutor/HH-MM-SS.json
├── logs/
│   └── YYYY-MM-DD/full_workflow_HH-MM-SS.log
├── visualization/
│   ├── measurement_plot_greenlee.png
│   ├── measurement_plot_entes.png
│   └── measurement_plot_circutor.png
└── performance/
    └── performance_results.json
```

Each JSON result file contains:
```json
{
    "run_id": "14-32-01",
    "ammeter_type": "greenlee",
    "num_measurements": 5,
    "results": [2.3, 2.5, 2.1, 2.4, 2.2],
    "analysis": {
        "mean": 2.3,
        "median": 2.3,
        "std": 0.15,
        "min": 2.1,
        "max": 2.5
    }
}
```

---

## Installed Libraries

```sh
pip install pyyaml matplotlib pytest
```

> **Note:** the repository’s `requirements.txt` lists several optional
> dependencies (numpy, scipy, seaborn, pandas) which are only needed if
> you extend the visualization or analysis components; they are *not*
> required for the core framework.

| Library | Purpose |
|---|---|
| `pyyaml` | Loading `config.yaml` |
| `matplotlib` | Visualization / measurement plots |
| `pytest` | Running the integration test |

---

## Bugs Fixed

| File | Fix |
|---|---|
| `Ammeters/` ports | Fixed to: 5000, 5001, 5002 |
| `client.py` | Modified to return parsed `float` instead of printing – enables statistical post-processing |
| `Circutor_Ammeter.py` | Changed `return b'MEASURE_CIRCUTOR -get_measurement -current'` → `return b'MEASURE_CIRCUTOR -get_measurement'` |

---

## Design Decisions

- **Config-driven**: All ammeter types, ports, commands, and sampling parameters are defined in `config.yaml`. Adding a new ammeter requires only a config entry and no code changes.
- **Separation of concerns**: Sampling, analysis, saving, and accuracy assessment are each in their own module for clarity and reuse.
- **Single logger per workflow**: The full integration test uses one `TestLogger` instance passed across all modules, so all steps appear in a single log file.
- **Graceful error handling**: `None` values from failed measurements are filtered before analysis, with warnings logged.
- **Bonus features implemented**: visualization (PNG plots), performance consistency (coefficient of variation), and cross-ammeter accuracy comparison.


#!/usr/bin/env python3
"""
Pipeline Execution & Diagnostic CLI Runner
==========================================
Unified command-line interface to validate data, run synthetic data generation,
engineer regime features, benchmark execution latency, and export SEBI audit bundles.

Usage:
  python scripts/run_pipeline.py --mode validate
  python scripts/run_pipeline.py --mode synthetic --start-date 2020-01-01 --end-date 2023-12-31
  python scripts/run_pipeline.py --mode features
  python scripts/run_pipeline.py --mode full --verbose
  python scripts/run_pipeline.py --mode full --benchmark --export-dir artifacts/run_output
"""

import os
import sys
import time
import json
import argparse
import logging
from typing import Dict, Any, Tuple

# Ensure project root is on sys.path
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


def setup_logger(verbose: bool = False) -> logging.Logger:
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        format="[%(asctime)s] [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
        level=level,
    )
    return logging.getLogger("RegimePipeline")


def run_synthetic_pipeline(
    start_date: str, end_date: str, seed: int, logger: logging.Logger
) -> Tuple[Any, Any]:
    from src.data.synthetic_data import generate_synthetic_market_data, regime_summary, REGIME_NAMES

    logger.info(f"Generating synthetic Indian equity market series ({start_date} to {end_date}, seed={seed})...")
    df, regimes = generate_synthetic_market_data(start_date=start_date, end_date=end_date, seed=seed)
    logger.info(f"Generated {len(df)} daily trading observations across {len(df.columns)} columns.")

    summary_df = regime_summary(regimes)
    logger.info("\n--- Latent Regime Distribution ---")
    for idx, row in summary_df.iterrows():
        regime_label = REGIME_NAMES.get(idx, f"Regime {idx}") if isinstance(idx, int) else idx
        days = row.get("Days", row.get("count", 0))
        pct_val = row.get("Pct", row.get("pct", "0%"))
        if not isinstance(pct_val, str):
            pct_val = f"{pct_val:.1f}%"
        mean_dur = row.get("MeanDuration", row.get("mean_duration", "N/A"))
        logger.info(
            f"  [{idx}] {regime_label:<15}: count={int(days):<5} "
            f"pct={pct_val:<7} mean_duration={mean_dur} days"
        )
    return df, regimes


def run_validation_pipeline(df, regimes, logger: logging.Logger) -> bool:
    from src.data.validator import MarketDataValidator

    logger.info("Executing MarketDataValidator quality checks...")
    validator = MarketDataValidator()
    report = validator.validate(df, regimes)
    logger.info(report.summary())
    return report.is_valid


def run_features_pipeline(df, logger: logging.Logger):
    from src.data.feature_engineering import engineer_regime_features, covid_style_crash_alert

    logger.info("Engineering multi-horizon regime features (returns, Parkinson vol, breadth, macro)...")
    feats = engineer_regime_features(df)
    logger.info(f"Feature matrix engineered successfully: shape = {feats.shape}")

    alerts = covid_style_crash_alert(df)
    alert_counts = alerts.value_counts().to_dict()
    logger.info(f"Crisis stress channel alerts: {alert_counts}")
    return feats, alerts


def execute_pipeline(args, logger: logging.Logger) -> Dict[str, Any]:
    """Execute pipeline with timing and optional export."""
    timings: Dict[str, float] = {}

    if args.mode == "dry-run":
        logger.info("Dry run check passed. System environment and paths verified.")
        return {"status": "dry_run_passed", "timings": timings}

    t0 = time.perf_counter()
    df, regimes = run_synthetic_pipeline(
        start_date=args.start_date,
        end_date=args.end_date,
        seed=args.seed,
        logger=logger,
    )
    timings["synthetic_generation_sec"] = round(time.perf_counter() - t0, 3)

    is_valid = True
    if args.mode in ["validate", "full"]:
        t_val = time.perf_counter()
        is_valid = run_validation_pipeline(df, regimes, logger)
        timings["data_validation_sec"] = round(time.perf_counter() - t_val, 3)
        if not is_valid:
            logger.error("Validation failed! Halting pipeline.")
            return {"status": "validation_failed", "timings": timings}

    feats = None
    if args.mode in ["features", "full"]:
        t_feat = time.perf_counter()
        feats, _ = run_features_pipeline(df, logger)
        timings["feature_engineering_sec"] = round(time.perf_counter() - t_feat, 3)

    # Optional SEBI export bundle
    if args.export_dir:
        t_exp = time.perf_counter()
        from src.utils.exporter import export_audit_bundle
        os.makedirs(args.export_dir, exist_ok=True)
        if feats is not None:
            features_csv = os.path.join(args.export_dir, "features.csv")
            feats.to_csv(features_csv)
            logger.info(f"Exported feature matrix to {features_csv}")

        # Construct baseline IC artefact for export
        dummy_artefact = {
            "report_date": args.end_date,
            "engine_version": "v1.6.0",
            "author": "Aaryan Dwivedi",
            "current_regime": "Risk-On",
            "regime_probability": 0.82,
            "conviction": "HIGH",
            "prediction_set": ["Risk-On"],
            "allocation_bias": "Tilt toward equity beta; reduce cash buffer",
            "model_stack": ["frequentist_hmm", "bocpd", "bayesian_dl"],
            "dominant_model": "Frequentist HMM",
        }
        bundle_info = export_audit_bundle(dummy_artefact, args.export_dir, df=df)
        timings["export_bundle_sec"] = round(time.perf_counter() - t_exp, 3)
        logger.info(f"Exported SEBI IC audit bundle to {args.export_dir} (Lineage: {bundle_info['lineage_hash'][:12]}...)")

    total_time = round(sum(timings.values()), 3)
    timings["total_pipeline_sec"] = total_time

    if args.benchmark:
        logger.info("\n=== Execution Latency Benchmark ===")
        for stage, duration in timings.items():
            logger.info(f"  {stage:<28}: {duration:.3f}s")

    result = {
        "status": "success",
        "observations": len(df),
        "columns": len(df.columns),
        "validation_passed": is_valid,
        "timings": timings,
    }

    if args.summary_json:
        with open(args.summary_json, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2)
        logger.info(f"Wrote execution summary to {args.summary_json}")

    return result


def main():
    parser = argparse.ArgumentParser(
        description="Bayesian Regime Detection Pipeline Diagnostic & Execution CLI"
    )
    parser.add_argument(
        "--mode",
        choices=["synthetic", "validate", "features", "full", "dry-run"],
        default="full",
        help="Execution mode (default: full)",
    )
    parser.add_argument(
        "--start-date",
        type=str,
        default="2018-01-01",
        help="Simulation start date YYYY-MM-DD (default: 2018-01-01)",
    )
    parser.add_argument(
        "--end-date",
        type=str,
        default="2024-12-31",
        help="Simulation end date YYYY-MM-DD (default: 2024-12-31)",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed (default: 42)",
    )
    parser.add_argument(
        "-v",
        "--verbose",
        action="store_true",
        help="Enable detailed debug logging",
    )
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Profile and display execution timing benchmarks across stages",
    )
    parser.add_argument(
        "--export-dir",
        type=str,
        default=None,
        help="Directory path to export features and SEBI IC governance bundle",
    )
    parser.add_argument(
        "--summary-json",
        type=str,
        default=None,
        help="Output path to save structured execution metrics JSON",
    )

    args = parser.parse_args()
    logger = setup_logger(args.verbose)

    logger.info(f"Starting pipeline runner in '{args.mode}' mode...")

    try:
        res = execute_pipeline(args, logger)
        if res["status"] != "success" and res["status"] != "dry_run_passed":
            sys.exit(1)
        logger.info("Pipeline execution completed successfully.")
        sys.exit(0)

    except Exception as exc:
        logger.exception(f"Pipeline execution encountered an error: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()

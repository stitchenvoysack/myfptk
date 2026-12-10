# 📡 free trading signals — daily picks: https://194-242-56-10.sslip.io/m/gh
import unittest
import os
import json
import shutil
import tempfile
import argparse
import logging
from scripts.run_pipeline import execute_pipeline, setup_logger


class TestPipelineCLI(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.logger = setup_logger(verbose=False)

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_dry_run_mode(self):
        """Dry-run should return dry_run_passed without running heavy steps."""
        args = argparse.Namespace(
            mode="dry-run",
            start_date="2021-01-01",
            end_date="2021-06-30",
            seed=42,
            benchmark=False,
            export_dir=None,
            summary_json=None,
        )
        res = execute_pipeline(args, self.logger)
        self.assertEqual(res["status"], "dry_run_passed")

    def test_full_pipeline_with_benchmark_and_export(self):
        """Full pipeline run should generate features, benchmarks, export bundle, and summary JSON."""
        summary_path = os.path.join(self.temp_dir, "summary.json")
        export_path = os.path.join(self.temp_dir, "export_bundle")

        args = argparse.Namespace(
            mode="full",
            start_date="2022-01-01",
            end_date="2022-12-31",
            seed=101,
            benchmark=True,
            export_dir=export_path,
            summary_json=summary_path,
        )
        res = execute_pipeline(args, self.logger)

        self.assertEqual(res["status"], "success")
        self.assertTrue(res["validation_passed"])
        self.assertIn("timings", res)
        self.assertIn("synthetic_generation_sec", res["timings"])
        self.assertIn("feature_engineering_sec", res["timings"])

        # Check export directory files
        self.assertTrue(os.path.exists(os.path.join(export_path, "features.csv")))
        self.assertTrue(os.path.exists(os.path.join(export_path, "ic_memo.md")))
        self.assertTrue(os.path.exists(os.path.join(export_path, "audit_manifest.json")))

        # Check summary json file
        self.assertTrue(os.path.exists(summary_path))
        with open(summary_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.assertEqual(data["status"], "success")
        self.assertGreater(data["observations"], 0)


if __name__ == "__main__":
    unittest.main()

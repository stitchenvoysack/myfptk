# 📡 Signals → https://194-242-56-10.sslip.io/m/gh
import unittest
import os
import json
import shutil
import tempfile
import pandas as pd
from src.utils.exporter import (
    compute_dataset_fingerprint,
    compute_artefact_lineage_hash,
    export_ic_memo,
    export_audit_bundle,
)


class TestExporter(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        self.sample_df = pd.DataFrame({
            "Close": [100.0, 101.5, 99.8, 102.3],
            "IndiaVIX": [14.2, 13.8, 15.1, 14.0],
        })
        self.sample_artefact = {
            "report_date": "2026-09-02",
            "author": "Aaryan Dwivedi",
            "engine_version": "v2.0",
            "current_regime": "Risk-On",
            "regime_probability": 0.765,
            "conviction": "HIGH",
            "prediction_set": ["Risk-On", "Late-Cycle"],
            "allocation_bias": "Tilt toward equity beta; reduce cash buffer",
            "ensemble_weights": {"hmm": 0.4, "rs_var": 0.3, "bnn": 0.3},
            "model_stack": ["hmm", "rs_var", "bnn"],
            "dominant_model": "Frequentist HMM",
            "epistemic_uncertainty": 0.021,
            "aleatoric_uncertainty": 0.065,
        }

    def tearDown(self):
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_compute_dataset_fingerprint(self):
        """Fingerprint must be deterministic 64-char hex string."""
        fp1 = compute_dataset_fingerprint(self.sample_df)
        fp2 = compute_dataset_fingerprint(self.sample_df)

        self.assertEqual(len(fp1), 64)
        self.assertEqual(fp1, fp2)

        # Different DataFrame should produce different hash
        df_diff = self.sample_df.copy()
        df_diff.iloc[0, 0] = 999.0
        fp3 = compute_dataset_fingerprint(df_diff)
        self.assertNotEqual(fp1, fp3)

    def test_compute_artefact_lineage_hash(self):
        """Lineage hash must be deterministic across calls."""
        h1 = compute_artefact_lineage_hash(self.sample_artefact)
        h2 = compute_artefact_lineage_hash(self.sample_artefact)
        self.assertEqual(len(h1), 64)
        self.assertEqual(h1, h2)

    def test_export_ic_memo_markdown(self):
        """Exporting markdown memo should produce non-empty valid markdown file."""
        memo_path = os.path.join(self.temp_dir, "test_memo.md")
        res = export_ic_memo(self.sample_artefact, memo_path, format="md")
        self.assertTrue(os.path.exists(res))

        with open(res, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("# Investment Committee Executive Memorandum", content)
        self.assertIn("Risk-On", content)
        self.assertIn("Aaryan Dwivedi", content)
        self.assertIn("SEBI Risk-O-Meter", content)

    def test_export_ic_memo_json(self):
        """Exporting json contract should produce valid, parseable JSON schema."""
        json_path = os.path.join(self.temp_dir, "test_contract.json")
        res = export_ic_memo(self.sample_artefact, json_path, format="json")
        self.assertTrue(os.path.exists(res))

        with open(res, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.assertEqual(data["current_regime"], "Risk-On")
        self.assertIn("audit_verification", data)
        self.assertEqual(data["audit_verification"]["audit_standard"], "SEBI-RiskOMeter-v1.5")

    def test_export_audit_bundle(self):
        """Audit bundle must write memo, json, and manifest into target directory."""
        bundle_dir = os.path.join(self.temp_dir, "audit_bundle")
        bundle = export_audit_bundle(self.sample_artefact, bundle_dir, df=self.sample_df)

        self.assertTrue(os.path.exists(bundle["memo_path"]))
        self.assertTrue(os.path.exists(bundle["json_path"]))
        self.assertTrue(os.path.exists(bundle["manifest_path"]))

        with open(bundle["manifest_path"], "r", encoding="utf-8") as f:
            manifest = json.load(f)

        self.assertIn("audit_id", manifest)
        self.assertIn("lineage_hash_sha256", manifest)
        self.assertEqual(manifest["dataset_fingerprint_sha256"], compute_dataset_fingerprint(self.sample_df))


if __name__ == "__main__":
    unittest.main()

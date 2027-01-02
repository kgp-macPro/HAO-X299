import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import zipfile

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("continuity_summary", ROOT / "collect.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)


class SummaryTests(unittest.TestCase):
    def test_candidate_checks_and_fixed_fields(self):
        data = m.summary("26B131\n", "\n".join(m.NETWORK.values()), "lo0 en5 awdl0", 0x803, dict(m.RUNTIME))
        self.assertTrue(data["target_build_matches"])
        self.assertTrue(data["current_boot_has_snapshot_helper_bits"])
        self.assertFalse(data["maintenance_boot_or_rollback_qualified"])
        self.assertTrue(all(data["loaded_candidate_components"].values()))
        self.assertTrue(all(x["matches_candidate"] for x in data["runtime"].values()))

    def test_unknown_queries_are_not_success(self):
        data = m.summary(None, None, None, None, {})
        self.assertIsNone(data["target_build_matches"])
        self.assertIsNone(data["awdl0_present"])
        self.assertIsNone(data["current_boot_has_snapshot_helper_bits"])
        self.assertTrue(all(x is None for x in data["loaded_candidate_components"].values()))

    def test_sip_enabled_and_wrong_components_remain_visible(self):
        data = m.summary("25G450", "other driver", "en0", 0, {name: "0" * 64 for name in m.RUNTIME})
        self.assertFalse(data["current_boot_has_snapshot_helper_bits"])
        self.assertFalse(data["target_build_matches"])
        self.assertFalse(data["awdl0_present"])
        self.assertFalse(any(data["loaded_candidate_components"].values()))
        self.assertFalse(any(x["matches_candidate"] for x in data["runtime"].values()))

    def test_command_names_keys_and_identifiers_never_enter_archive(self):
        secret = "SYNTHETIC_PAIRING_SECRET_DEVICE_NAME_PRIVATE_PATH"
        data = m.summary(secret, secret + m.NETWORK["custom_simplebcm"], secret + " awdl0", 0x802,
                         {name: secret for name in m.RUNTIME})
        with tempfile.TemporaryDirectory() as d:
            archive = m.write_report(d, data)
            with zipfile.ZipFile(archive) as z:
                self.assertEqual(set(z.namelist()), {"summary.json", "TEST-RESULTS.txt"})
                for name in z.namelist():
                    self.assertNotIn(secret, z.read(name).decode())
                self.assertEqual(json.loads(z.read("summary.json")), data)
            self.assertEqual(archive.stat().st_mode & 0o777, 0o600)

    def test_failed_command_does_not_export_stderr(self):
        fake = type("Result", (), {"returncode": 1, "stdout": "PRIVATE", "stderr": "PAIRING_SECRET"})()
        with patch.object(m.subprocess, "run", return_value=fake):
            self.assertIsNone(m.query(["read-only-tool"]))

    def test_report_collection_uses_only_three_readonly_queries(self):
        with patch.object(m, "query", side_effect=["26B131", "", "awdl0"]) as query, \
             patch.object(m, "csr_mask", return_value=0x802), \
             patch.object(m, "digest", return_value=None):
            data = m.collect_summary()
        self.assertEqual([x.args[0] for x in query.call_args_list], [
            ["/usr/bin/sw_vers", "-buildVersion"],
            ["/usr/bin/kmutil", "showloaded", "--list-only"],
            ["/sbin/ifconfig", "-l"],
        ])
        self.assertTrue(data["awdl0_present"])


if __name__ == "__main__":
    unittest.main()

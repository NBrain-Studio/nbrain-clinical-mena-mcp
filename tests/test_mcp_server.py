import json
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from nbrain_clinical_mena_mcp.server import handle_rpc


class McpServerTests(unittest.TestCase):
    def test_initialize_list_and_all_10_tools(self):
        init = handle_rpc({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "nbrain-clinical-mena-mcp")
        tl = handle_rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        self.assertEqual(len(tl["result"]["tools"]), 10)

        calls = [
            ("convert_loinc_lab_unit", {"code_or_key": "2160-0", "value": "1.00", "to_system": "SI"}),
            ("calculate_ckd_epi_2021_egfr", {"creatinine": "88.4", "age": 50, "sex": "M", "unit": "umol/L"}),
            ("calculate_meld_na_and_sampson_ldl", {"mode": "sampson_ldl", "total_chol_mg_dl": "240", "hdl_mg_dl": "40", "triglycerides_mg_dl": "450"}),
            ("triage_critical_lab_panic", {"code_or_key": "2823-3", "value": "6.5"}),
            ("convert_hl7_oru_to_fhir_r4", {"hl7_message": "MSH|^~\\&|LAB|EG|NPHIES|SA|||ORU^R01|1|P|2.5.1\rPID|1||P1||Badr^Nadeem\rOBX|1|NM|2345-7^Glucose||92|mg/dL"}),
            ("validate_saudi_spl_address", {"short_address": "RRRD2929"}),
            ("convert_egyptian_cadastre_fqs", {"direction": "fqs_to_m2", "feddan": 6, "qirat": 0, "sahm": "0"}),
            ("project_wgs84_utm_geodesy", {"lat": 24.7136, "lon": 46.6753}),
            ("normalize_mena_phone_e164", {"phone": "+966 (0) 50 123 4567"}),
            ("optimize_sms_gsm7_segments", {"text": "Hello “World” — OTP 123456", "sanitize": True}),
        ]
        for idx, (tname, args) in enumerate(calls, start=10):
            resp = handle_rpc({"jsonrpc": "2.0", "id": idx, "method": "tools/call", "params": {"name": tname, "arguments": args}})
            self.assertFalse(resp["result"]["isError"], f"Tool failed: {tname}")
            parsed = json.loads(resp["result"]["content"][0]["text"])
            self.assertIsInstance(parsed, dict)


if __name__ == "__main__":
    unittest.main()

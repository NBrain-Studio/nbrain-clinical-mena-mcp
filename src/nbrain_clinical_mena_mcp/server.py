"""Zero-dependency JSON-RPC 2.0 Model Context Protocol (MCP 2025-06-18) stdio server."""
from __future__ import annotations

import json
import sys
from typing import Any, Dict

from . import cadastre, clinical_lab, telecom

TOOLS = [
    {
        "name": "convert_loinc_lab_unit",
        "description": "Exact stoichiometric Decimal unit conversion between Egypt conventional (mg/dL) and GCC/SI (mmol/L, umol/L) across 23 LOINC clinical analytes.",
        "inputSchema": {
            "type": "object",
            "properties": {"code_or_key": {"type": "string"}, "value": {"type": "string"}, "to_system": {"type": "string", "enum": ["SI", "CONV"]}},
            "required": ["code_or_key", "value"],
        },
    },
    {
        "name": "calculate_ckd_epi_2021_egfr",
        "description": "2021 CKD-EPI Race-Free Creatinine eGFR (NEJM 2021) + KDIGO G1-G5 stage accepting mg/dL or umol/L.",
        "inputSchema": {
            "type": "object",
            "properties": {"creatinine": {"type": "string"}, "age": {"type": "number"}, "sex": {"type": "string", "enum": ["M", "F"]}, "unit": {"type": "string"}},
            "required": ["creatinine", "age", "sex"],
        },
    },
    {
        "name": "calculate_meld_na_and_sampson_ldl",
        "description": "Calculates OPTN/UNOS MELD-Na score or Sampson-NIH Equation 2 LDL-C (valid up to TG <= 800 mg/dL).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "mode": {"type": "string", "enum": ["meld_na", "sampson_ldl"]},
                "bilirubin_mg_dl": {"type": "string"}, "inr": {"type": "string"}, "creatinine_mg_dl": {"type": "string"}, "sodium_mmol_l": {"type": "string"},
                "total_chol_mg_dl": {"type": "string"}, "hdl_mg_dl": {"type": "string"}, "triglycerides_mg_dl": {"type": "string"},
            },
            "required": ["mode"],
        },
    },
    {
        "name": "triage_critical_lab_panic",
        "description": "Evaluates LOINC lab values against CAP/CLIA panic thresholds with bilingual Arabic/English escalation notes.",
        "inputSchema": {
            "type": "object",
            "properties": {"code_or_key": {"type": "string"}, "value": {"type": "string"}, "unit": {"type": "string"}},
            "required": ["code_or_key", "value"],
        },
    },
    {
        "name": "convert_hl7_oru_to_fhir_r4",
        "description": "Translates HL7 v2.5.1 ORU^R01 laboratory segments (MSH|PID|OBR|OBX) into an HL7 FHIR R4 DiagnosticReport Bundle.",
        "inputSchema": {"type": "object", "properties": {"hl7_message": {"type": "string"}}, "required": ["hl7_message"]},
    },
    {
        "name": "validate_saudi_spl_address",
        "description": "Validates Saudi Post (SPL) 8-char National Short Address (e.g. RRRD2929) and resolves ISO region.",
        "inputSchema": {"type": "object", "properties": {"short_address": {"type": "string"}}, "required": ["short_address"]},
    },
    {
        "name": "convert_egyptian_cadastre_fqs",
        "description": "Exact statutory Kassaba rational conversion between Egyptian (Feddan, Qirat, Sahm) and square meters.",
        "inputSchema": {
            "type": "object",
            "properties": {"direction": {"type": "string", "enum": ["fqs_to_m2", "m2_to_fqs"]}, "feddan": {"type": "integer"}, "qirat": {"type": "integer"}, "sahm": {"type": "string"}, "square_meters": {"type": "string"}},
            "required": ["direction"],
        },
    },
    {
        "name": "project_wgs84_utm_geodesy",
        "description": "Projects WGS84/KSA MTRF-2000 (lat, lon) to UTM Easting/Northing across MENA Zones 35N-40N.",
        "inputSchema": {"type": "object", "properties": {"lat": {"type": "number"}, "lon": {"type": "number"}}, "required": ["lat", "lon"]},
    },
    {
        "name": "normalize_mena_phone_e164",
        "description": "Normalizes Arabic/Latin phone numbers across 18 Arab countries into ITU-T E.164 with MNO carrier detection.",
        "inputSchema": {"type": "object", "properties": {"phone": {"type": "string"}, "default_country": {"type": "string"}}, "required": ["phone"]},
    },
    {
        "name": "optimize_sms_gsm7_segments",
        "description": "Calculates 3GPP TS 23.038 GSM-7 vs UCS-2 SMS billing segments and rescues smart-quote texts back to GSM-7.",
        "inputSchema": {"type": "object", "properties": {"text": {"type": "string"}, "sanitize": {"type": "boolean"}}, "required": ["text"]},
    },
]


def dispatch_tool(name: str, args: Dict[str, Any]) -> Any:
    if name == "convert_loinc_lab_unit":
        return clinical_lab.convert_analyte(args["code_or_key"], args["value"], args.get("to_system", "SI"))
    if name == "calculate_ckd_epi_2021_egfr":
        return clinical_lab.ckd_epi_2021_egfr(args["creatinine"], float(args["age"]), args["sex"], args.get("unit", "mg/dL"))
    if name == "calculate_meld_na_and_sampson_ldl":
        if args["mode"] == "meld_na":
            return clinical_lab.meld_na_score(args["bilirubin_mg_dl"], args["inr"], args["creatinine_mg_dl"], args["sodium_mmol_l"])
        return clinical_lab.sampson_nih_ldl(args["total_chol_mg_dl"], args["hdl_mg_dl"], args["triglycerides_mg_dl"])
    if name == "triage_critical_lab_panic":
        return clinical_lab.evaluate_lab_value(args["code_or_key"], args["value"], args.get("unit"))
    if name == "convert_hl7_oru_to_fhir_r4":
        return clinical_lab.hl7_oru_to_fhir_bundle(args["hl7_message"])
    if name == "validate_saudi_spl_address":
        return cadastre.parse_saudi_short_address(args["short_address"])
    if name == "convert_egyptian_cadastre_fqs":
        if args["direction"] == "fqs_to_m2":
            return cadastre.fqs_to_m2(int(args.get("feddan", 0)), int(args.get("qirat", 0)), args.get("sahm", 0))
        return cadastre.m2_to_fqs(args["square_meters"])
    if name == "project_wgs84_utm_geodesy":
        return cadastre.wgs84_to_utm(float(args["lat"]), float(args["lon"]))
    if name == "normalize_mena_phone_e164":
        return telecom.parse_mena_phone(args["phone"], args.get("default_country"))
    if name == "optimize_sms_gsm7_segments":
        return telecom.sanitize_for_gsm7(args["text"]) if args.get("sanitize") else telecom.sms_segment_metrics(args["text"])
    raise KeyError(f"Unknown MCP tool: {name}")


def handle_rpc(msg: Dict[str, Any]) -> Dict[str, Any] | None:
    method = msg.get("method", "")
    req_id = msg.get("id")
    if req_id is None:
        return None
    try:
        if method == "initialize":
            result = {
                "protocolVersion": "2025-06-18",
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": "nbrain-clinical-mena-mcp", "version": "1.0.0"},
            }
        elif method == "tools/list":
            result = {"tools": TOOLS}
        elif method == "tools/call":
            params = msg.get("params") or {}
            out = dispatch_tool(params["name"], params.get("arguments") or {})
            result = {"content": [{"type": "text", "text": json.dumps(out, ensure_ascii=False)}], "isError": False}
        elif method == "ping":
            result = {}
        else:
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"Method not found: {method}"}}
        return {"jsonrpc": "2.0", "id": req_id, "result": result}
    except Exception as exc:
        return {"jsonrpc": "2.0", "id": req_id, "result": {"content": [{"type": "text", "text": str(exc)}], "isError": True}}


def main() -> None:
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        resp = handle_rpc(json.loads(line))
        if resp is not None:
            sys.stdout.write(json.dumps(resp, ensure_ascii=False) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()

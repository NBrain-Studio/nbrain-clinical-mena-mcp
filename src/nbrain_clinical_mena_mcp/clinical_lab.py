"""nbrain-clinical-lab-loinc: Zero-dependency Clinical Laboratory Diagnostics, LOINC SI<->Conventional
Molecular-Weight Converter, 2021 CKD-EPI Race-Free eGFR, MELD-Na, Sampson-NIH LDL-C, CAP Critical Panic-Value
Triage & HL7 v2.5.1 ORU^R01 -> HL7 FHIR R4 Bundle SDK.

Engineered by Eng. Nadeem Mohamed Badr El-Din (https://nadeembadr.com) at NBrain (https://nbra.in).
"""
from __future__ import annotations

import math
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Dict, List, Optional

__all__ = [
    "ANALYTES",
    "KEY_TO_LOINC",
    "convert_analyte",
    "hba1c_convert",
    "ckd_epi_2021_egfr",
    "cockcroft_gault_crcl",
    "meld_na_score",
    "corrected_calcium",
    "corrected_anion_gap",
    "sampson_nih_ldl",
    "evaluate_lab_value",
    "hl7_oru_to_fhir_bundle",
]

ANALYTES: Dict[str, Dict[str, Any]] = {
  "2345-7": {
    "key": "glucose",
    "name_en": "Glucose (Serum/Plasma)",
    "name_ar": "سكر الدم",
    "conv_unit": "mg/dL",
    "si_unit": "mmol/L",
    "num": "10",
    "den": "180.156",
    "si_dec": 2,
    "conv_dec": 1,
    "ref_conv": [
      70.0,
      99.0
    ],
    "panic_conv": [
      45.0,
      450.0
    ]
  },
  "2160-0": {
    "key": "creatinine",
    "name_en": "Creatinine (Serum)",
    "name_ar": "الكرياتينين",
    "conv_unit": "mg/dL",
    "si_unit": "umol/L",
    "num": "10000",
    "den": "113.118",
    "si_dec": 1,
    "conv_dec": 2,
    "ref_conv": [
      0.6,
      1.2
    ],
    "panic_conv": [
      0.2,
      7.4
    ]
  },
  "3094-0": {
    "key": "bun",
    "name_en": "Blood Urea Nitrogen (BUN / Urea)",
    "name_ar": "نيتروجين يوريا الدم",
    "conv_unit": "mg/dL",
    "si_unit": "mmol/L",
    "num": "10",
    "den": "28.0134",
    "si_dec": 2,
    "conv_dec": 1,
    "ref_conv": [
      7.0,
      20.0
    ],
    "panic_conv": [
      2.0,
      100.0
    ]
  },
  "2093-3": {
    "key": "cholesterol_total",
    "name_en": "Total Cholesterol",
    "name_ar": "الكوليسترول الكلي",
    "conv_unit": "mg/dL",
    "si_unit": "mmol/L",
    "num": "10",
    "den": "386.654",
    "si_dec": 2,
    "conv_dec": 1,
    "ref_conv": [
      125.0,
      199.0
    ],
    "panic_conv": [
      40.0,
      500.0
    ]
  },
  "2085-9": {
    "key": "hdl",
    "name_en": "HDL Cholesterol",
    "name_ar": "الكوليسترول النافع",
    "conv_unit": "mg/dL",
    "si_unit": "mmol/L",
    "num": "10",
    "den": "386.654",
    "si_dec": 2,
    "conv_dec": 1,
    "ref_conv": [
      40.0,
      90.0
    ],
    "panic_conv": [
      10.0,
      150.0
    ]
  },
  "13457-7": {
    "key": "ldl",
    "name_en": "LDL Cholesterol",
    "name_ar": "الكوليسترول الضار",
    "conv_unit": "mg/dL",
    "si_unit": "mmol/L",
    "num": "10",
    "den": "386.654",
    "si_dec": 2,
    "conv_dec": 1,
    "ref_conv": [
      50.0,
      99.0
    ],
    "panic_conv": [
      15.0,
      300.0
    ]
  },
  "2571-8": {
    "key": "triglycerides",
    "name_en": "Triglycerides",
    "name_ar": "الدهون الثلاثية",
    "conv_unit": "mg/dL",
    "si_unit": "mmol/L",
    "num": "10",
    "den": "885.7",
    "si_dec": 2,
    "conv_dec": 1,
    "ref_conv": [
      40.0,
      149.0
    ],
    "panic_conv": [
      20.0,
      1000.0
    ]
  },
  "1975-2": {
    "key": "bilirubin_total",
    "name_en": "Total Bilirubin",
    "name_ar": "البيليروبين الكلي",
    "conv_unit": "mg/dL",
    "si_unit": "umol/L",
    "num": "10000",
    "den": "584.662",
    "si_dec": 1,
    "conv_dec": 2,
    "ref_conv": [
      0.2,
      1.2
    ],
    "panic_conv": [
      0.0,
      15.0
    ]
  },
  "1968-7": {
    "key": "bilirubin_direct",
    "name_en": "Direct Bilirubin",
    "name_ar": "البيليروبين المباشر",
    "conv_unit": "mg/dL",
    "si_unit": "umol/L",
    "num": "10000",
    "den": "584.662",
    "si_dec": 1,
    "conv_dec": 2,
    "ref_conv": [
      0.0,
      0.3
    ],
    "panic_conv": [
      0.0,
      10.0
    ]
  },
  "3084-1": {
    "key": "uric_acid",
    "name_en": "Uric Acid",
    "name_ar": "حمض اليوريك",
    "conv_unit": "mg/dL",
    "si_unit": "umol/L",
    "num": "10000",
    "den": "168.11",
    "si_dec": 1,
    "conv_dec": 2,
    "ref_conv": [
      3.5,
      7.2
    ],
    "panic_conv": [
      1.0,
      13.0
    ]
  },
  "17861-6": {
    "key": "calcium",
    "name_en": "Calcium (Total)",
    "name_ar": "الكالسيوم الكلي",
    "conv_unit": "mg/dL",
    "si_unit": "mmol/L",
    "num": "10",
    "den": "40.078",
    "si_dec": 2,
    "conv_dec": 2,
    "ref_conv": [
      8.5,
      10.5
    ],
    "panic_conv": [
      6.5,
      13.0
    ]
  },
  "19123-9": {
    "key": "magnesium",
    "name_en": "Magnesium (Serum)",
    "name_ar": "المغنيسيوم",
    "conv_unit": "mg/dL",
    "si_unit": "mmol/L",
    "num": "10",
    "den": "24.305",
    "si_dec": 2,
    "conv_dec": 2,
    "ref_conv": [
      1.7,
      2.2
    ],
    "panic_conv": [
      1.0,
      4.9
    ]
  },
  "2777-1": {
    "key": "phosphorus",
    "name_en": "Inorganic Phosphorus",
    "name_ar": "الفوسفور",
    "conv_unit": "mg/dL",
    "si_unit": "mmol/L",
    "num": "10",
    "den": "30.9738",
    "si_dec": 2,
    "conv_dec": 2,
    "ref_conv": [
      2.5,
      4.5
    ],
    "panic_conv": [
      1.0,
      8.9
    ]
  },
  "2498-4": {
    "key": "iron",
    "name_en": "Serum Iron",
    "name_ar": "الحديد بالدم",
    "conv_unit": "ug/dL",
    "si_unit": "umol/L",
    "num": "10",
    "den": "55.845",
    "si_dec": 1,
    "conv_dec": 1,
    "ref_conv": [
      60.0,
      170.0
    ],
    "panic_conv": [
      15.0,
      400.0
    ]
  },
  "2524-7": {
    "key": "lactate",
    "name_en": "Venous/Arterial Lactate",
    "name_ar": "حمض اللاكتيك",
    "conv_unit": "mg/dL",
    "si_unit": "mmol/L",
    "num": "10",
    "den": "90.078",
    "si_dec": 2,
    "conv_dec": 1,
    "ref_conv": [
      4.5,
      19.8
    ],
    "panic_conv": [
      0.0,
      36.0
    ]
  },
  "1751-7": {
    "key": "albumin",
    "name_en": "Albumin (Serum)",
    "name_ar": "الألبومين",
    "conv_unit": "g/dL",
    "si_unit": "g/L",
    "num": "10",
    "den": "1",
    "si_dec": 1,
    "conv_dec": 2,
    "ref_conv": [
      3.5,
      5.2
    ],
    "panic_conv": [
      1.5,
      6.5
    ]
  },
  "718-7": {
    "key": "hemoglobin",
    "name_en": "Hemoglobin (Whole Blood)",
    "name_ar": "الهيموجلوبين",
    "conv_unit": "g/dL",
    "si_unit": "g/L",
    "num": "10",
    "den": "1",
    "si_dec": 1,
    "conv_dec": 1,
    "ref_conv": [
      12.0,
      17.5
    ],
    "panic_conv": [
      7.0,
      20.0
    ]
  },
  "2951-2": {
    "key": "sodium",
    "name_en": "Sodium (Serum)",
    "name_ar": "الصوديوم",
    "conv_unit": "mEq/L",
    "si_unit": "mmol/L",
    "num": "1",
    "den": "1",
    "si_dec": 1,
    "conv_dec": 1,
    "ref_conv": [
      135.0,
      145.0
    ],
    "panic_conv": [
      120.0,
      160.0
    ]
  },
  "2823-3": {
    "key": "potassium",
    "name_en": "Potassium (Serum)",
    "name_ar": "البوتاسيوم",
    "conv_unit": "mEq/L",
    "si_unit": "mmol/L",
    "num": "1",
    "den": "1",
    "si_dec": 2,
    "conv_dec": 2,
    "ref_conv": [
      3.5,
      5.1
    ],
    "panic_conv": [
      2.5,
      6.2
    ]
  },
  "2075-0": {
    "key": "chloride",
    "name_en": "Chloride (Serum)",
    "name_ar": "الكلوريد",
    "conv_unit": "mEq/L",
    "si_unit": "mmol/L",
    "num": "1",
    "den": "1",
    "si_dec": 1,
    "conv_dec": 1,
    "ref_conv": [
      98.0,
      107.0
    ],
    "panic_conv": [
      80.0,
      120.0
    ]
  },
  "1963-8": {
    "key": "bicarbonate",
    "name_en": "Bicarbonate (HCO3)",
    "name_ar": "البيكربونات",
    "conv_unit": "mEq/L",
    "si_unit": "mmol/L",
    "num": "1",
    "den": "1",
    "si_dec": 1,
    "conv_dec": 1,
    "ref_conv": [
      22.0,
      29.0
    ],
    "panic_conv": [
      10.0,
      40.0
    ]
  },
  "777-3": {
    "key": "platelets",
    "name_en": "Platelet Count",
    "name_ar": "الصفائح الدموية",
    "conv_unit": "10*3/uL",
    "si_unit": "10*9/L",
    "num": "1",
    "den": "1",
    "si_dec": 0,
    "conv_dec": 0,
    "ref_conv": [
      150.0,
      450.0
    ],
    "panic_conv": [
      20.0,
      1000.0
    ]
  },
  "6301-6": {
    "key": "inr",
    "name_en": "Prothrombin Time INR",
    "name_ar": "سيولة الدم INR",
    "conv_unit": "{INR}",
    "si_unit": "{INR}",
    "num": "1",
    "den": "1",
    "si_dec": 2,
    "conv_dec": 2,
    "ref_conv": [
      0.8,
      1.2
    ],
    "panic_conv": [
      0.4,
      5.0
    ]
  }
}
KEY_TO_LOINC: Dict[str, str] = {v["key"]: k for k, v in ANALYTES.items()}


def _dec(val: Any) -> Decimal:
    try:
        d = Decimal(str(val).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"Invalid numeric value: {val!r}") from exc
    if not d.is_finite():
        raise ValueError("Value must be finite")
    return d


def _q(d: Decimal, places: int) -> Decimal:
    return d.quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP)


def _resolve_loinc(code_or_key: str) -> str:
    s = str(code_or_key).strip()
    if s in ANALYTES:
        return s
    low = s.lower()
    if low in KEY_TO_LOINC:
        return KEY_TO_LOINC[low]
    raise KeyError(f"Unsupported LOINC code or analyte key: {code_or_key!r}")


def convert_analyte(code_or_key: str, value: Any, to_system: str = "SI") -> Dict[str, Any]:
    """Exact stoichiometric Decimal unit conversion between Egypt conventional and GCC/Europe SI units."""
    loinc = _resolve_loinc(code_or_key)
    meta = ANALYTES[loinc]
    v = _dec(value)
    if v < 0:
        raise ValueError("Analyte concentration cannot be negative")
    num = Decimal(meta["num"])
    den = Decimal(meta["den"])
    target = to_system.strip().upper()
    if target == "SI":
        raw = (v * num) / den
        out = _q(raw, meta["si_dec"])
        unit = meta["si_unit"]
        src_unit = meta["conv_unit"]
    elif target in ("CONV", "CONVENTIONAL", "US", "EG"):
        raw = (v * den) / num
        out = _q(raw, meta["conv_dec"])
        unit = meta["conv_unit"]
        src_unit = meta["si_unit"]
    else:
        raise ValueError("to_system must be 'SI' or 'CONV'")
    return {
        "loinc": loinc,
        "key": meta["key"],
        "value": str(out),
        "numeric": float(out),
        "unit": unit,
        "source_unit": src_unit,
    }


def hba1c_convert(value: Any, from_unit: str = "%") -> Dict[str, str]:
    """IFCC/NGSP Master Equation + Nathan ADAG estimated Average Glucose (eAG)."""
    v = _dec(value)
    if v <= 0:
        raise ValueError("HbA1c must be positive")
    u = from_unit.strip().lower()
    if u in ("%", "ngsp"):
        ngsp = _q(v, 1)
        ifcc = _q(Decimal("10.929") * (v - Decimal("2.15")), 1)
    elif u in ("mmol/mol", "ifcc"):
        ifcc = _q(v, 1)
        ngsp = _q(Decimal("0.09148") * v + Decimal("2.152"), 1)
    else:
        raise ValueError("from_unit must be '%' (NGSP) or 'mmol/mol' (IFCC)")
    eag_mg = _q(Decimal("28.7") * ngsp - Decimal("46.7"), 0)
    eag_mmol = _q((eag_mg * Decimal("10")) / Decimal("180.156"), 1)
    return {
        "loinc": "4548-4",
        "ngsp_percent": str(ngsp),
        "ifcc_mmol_mol": str(ifcc),
        "eag_mg_dl": str(eag_mg),
        "eag_mmol_l": str(eag_mmol),
    }


def ckd_epi_2021_egfr(creatinine: Any, age: float, sex: str, unit: str = "mg/dL") -> Dict[str, Any]:
    """2021 CKD-EPI Race-Free Creatinine eGFR (Inker et al., NEJM 2021;385:1737-1749) + KDIGO G1-G5 stage."""
    val = _dec(creatinine)
    if val <= 0:
        raise ValueError("Creatinine must be > 0")
    if age < 18 or age > 120:
        raise ValueError("CKD-EPI 2021 adult equation requires age in [18, 120]")
    u = unit.strip().lower()
    if u in ("umol/l", "µmol/l", "si"):
        scr = float((val * Decimal("113.118")) / Decimal("10000"))
    elif u in ("mg/dl", "conv"):
        scr = float(val)
    else:
        raise ValueError("unit must be 'mg/dL' or 'umol/L'")

    sx = sex.strip().upper()
    if sx in ("F", "FEMALE"):
        kappa, alpha, fem_mult = 0.7, -0.241, 1.012
    elif sx in ("M", "MALE"):
        kappa, alpha, fem_mult = 0.9, -0.302, 1.0
    else:
        raise ValueError("sex must be 'F' or 'M'")

    ratio = scr / kappa
    egfr = 142.0 * (min(ratio, 1.0) ** alpha) * (max(ratio, 1.0) ** -1.200) * (0.9938 ** float(age)) * fem_mult
    egfr_r = float(_q(Decimal(str(egfr)), 1))
    if egfr_r >= 90.0:
        stage = "G1"
    elif egfr_r >= 60.0:
        stage = "G2"
    elif egfr_r >= 45.0:
        stage = "G3a"
    elif egfr_r >= 30.0:
        stage = "G3b"
    elif egfr_r >= 15.0:
        stage = "G4"
    else:
        stage = "G5"
    return {"egfr_ml_min_1_73m2": egfr_r, "kdigo_stage": stage, "scr_mg_dl": round(scr, 3)}


def cockcroft_gault_crcl(creatinine_mg_dl: Any, age: float, weight_kg: float, sex: str) -> float:
    """Cockcroft-Gault Creatinine Clearance (mL/min) for renal medication dose adjustment."""
    scr = float(_dec(creatinine_mg_dl))
    if scr <= 0 or age <= 0 or weight_kg <= 0:
        raise ValueError("creatinine, age, and weight_kg must be > 0")
    mult = 0.85 if sex.strip().upper().startswith("F") else 1.0
    crcl = ((140.0 - float(age)) * float(weight_kg) * mult) / (72.0 * scr)
    return float(_q(Decimal(str(crcl)), 1))


def meld_na_score(bilirubin_mg_dl: Any, inr: Any, creatinine_mg_dl: Any, sodium_mmol_l: Any, dialysis_twice_past_week: bool = False) -> Dict[str, int]:
    """OPTN/UNOS MELD and MELD-Na score (clamped to [6, 40])."""
    bili = max(1.0, float(_dec(bilirubin_mg_dl)))
    inr_v = max(1.0, float(_dec(inr)))
    cr = 4.0 if dialysis_twice_past_week else min(4.0, max(1.0, float(_dec(creatinine_mg_dl))))
    na = min(137.0, max(125.0, float(_dec(sodium_mmol_l))))

    meld_i = 0.957 * math.log(cr) + 0.378 * math.log(bili) + 1.120 * math.log(inr_v) + 0.643
    meld_10 = float(_q(Decimal(str(meld_i)), 1)) * 10.0
    meld = int(_q(Decimal(str(meld_10)), 0))
    if meld > 11:
        meld_na_raw = meld + 1.32 * (137.0 - na) - (0.033 * meld * (137.0 - na))
        meld_na = int(_q(Decimal(str(meld_na_raw)), 0))
    else:
        meld_na = meld
    return {"meld": max(6, min(40, meld)), "meld_na": max(6, min(40, meld_na))}


def corrected_calcium(calcium_mg_dl: Any, albumin_g_dl: Any) -> float:
    """Payne Albumin-Corrected Total Calcium (mg/dL)."""
    ca = _dec(calcium_mg_dl)
    alb = _dec(albumin_g_dl)
    return float(_q(ca + Decimal("0.8") * (Decimal("4.0") - alb), 2))


def corrected_anion_gap(sodium: Any, chloride: Any, bicarbonate: Any, albumin_g_dl: Any = "4.0") -> Dict[str, float]:
    """Serum Anion Gap + Figge Albumin-Corrected Anion Gap (mEq/L)."""
    na, cl, hco3, alb = _dec(sodium), _dec(chloride), _dec(bicarbonate), _dec(albumin_g_dl)
    ag = na - (cl + hco3)
    c_ag = ag + Decimal("2.5") * (Decimal("4.0") - alb)
    return {"anion_gap": float(_q(ag, 1)), "corrected_anion_gap": float(_q(c_ag, 1))}


def sampson_nih_ldl(total_chol_mg_dl: Any, hdl_mg_dl: Any, triglycerides_mg_dl: Any) -> Dict[str, Optional[float]]:
    """Sampson-NIH Equation 2 LDL-C (JAMA Cardiol 2020; valid up to TG <= 800 mg/dL) + Friedewald."""
    tc = float(_dec(total_chol_mg_dl))
    hdl = float(_dec(hdl_mg_dl))
    tg = float(_dec(triglycerides_mg_dl))
    if tc <= 0 or hdl <= 0 or tg < 0 or tg > 800:
        raise ValueError("Sampson-NIH equation requires positive TC/HDL and TG in [0, 800] mg/dL")
    non_hdl = tc - hdl
    sampson = (tc / 0.948) - (hdl / 0.971) - ((tg / 8.56) + ((tg * non_hdl) / 2140.0) - ((tg * tg) / 16100.0)) - 9.44
    friedewald = float(_q(Decimal(str(tc - hdl - tg / 5.0)), 1)) if tg < 400.0 else None
    return {"sampson_ldl_mg_dl": float(_q(Decimal(str(sampson)), 1)), "friedewald_ldl_mg_dl": friedewald}


def evaluate_lab_value(code_or_key: str, value: Any, unit: Optional[str] = None) -> Dict[str, Any]:
    """CAP/CLIA reference & critical panic-value triage with bilingual Arabic/English explanations."""
    loinc = _resolve_loinc(code_or_key)
    meta = ANALYTES[loinc]
    v = _dec(value)
    u = (unit or meta["conv_unit"]).strip()
    if u.lower() == meta["si_unit"].lower() and meta["si_unit"].lower() != meta["conv_unit"].lower():
        conv_v = float((v * Decimal(meta["den"])) / Decimal(meta["num"]))
        si_v = float(v)
    else:
        conv_v = float(v)
        si_v = float((v * Decimal(meta["num"])) / Decimal(meta["den"]))

    r_lo, r_hi = meta["ref_conv"]
    p_lo, p_hi = meta["panic_conv"]
    if p_lo > 0 and conv_v <= p_lo:
        status, fhir_flag = "CRITICAL_PANIC_LOW", "LL"
        ar = f"إنذار حرج: انخفاض شديد في {meta['name_ar']} يستدعي إبلاغ الطبيب فوراً"
        en = f"CRITICAL PANIC LOW: Immediate physician notification required for {meta['name_en']}"
    elif conv_v >= p_hi:
        status, fhir_flag = "CRITICAL_PANIC_HIGH", "HH"
        ar = f"إنذار حرج: ارتفاع خطر في {meta['name_ar']} يستدعي التدخل الطبي العاجل"
        en = f"CRITICAL PANIC HIGH: Immediate clinical escalation required for {meta['name_en']}"
    elif conv_v < r_lo:
        status, fhir_flag = "LOW", "L"
        ar = f"{meta['name_ar']} أقل من المعدل الطبيعي المرجعي"
        en = f"{meta['name_en']} is below adult reference interval"
    elif conv_v > r_hi:
        status, fhir_flag = "HIGH", "H"
        ar = f"{meta['name_ar']} أعلى من المعدل الطبيعي المرجعي"
        en = f"{meta['name_en']} is above adult reference interval"
    else:
        status, fhir_flag = "NORMAL", "N"
        ar = f"{meta['name_ar']} ضمن النطاق الطبيعي المرجعي"
        en = f"{meta['name_en']} is within adult reference interval"

    return {
        "loinc": loinc,
        "key": meta["key"],
        "status": status,
        "fhir_interpretation": fhir_flag,
        "is_critical_panic": status.startswith("CRITICAL_"),
        "conventional_value": float(_q(Decimal(str(conv_v)), meta["conv_dec"])),
        "conventional_unit": meta["conv_unit"],
        "si_value": float(_q(Decimal(str(si_v)), meta["si_dec"])),
        "si_unit": meta["si_unit"],
        "summary_ar": ar,
        "summary_en": en,
    }


def hl7_oru_to_fhir_bundle(hl7_message: str) -> Dict[str, Any]:
    """Parses HL7 v2.5.1 ORU^R01 laboratory message into an HL7 FHIR R4 Bundle (DiagnosticReport + Observations)."""
    lines = [ln.strip() for ln in hl7_message.replace("\r\n", "\n").replace("\r", "\n").split("\n") if ln.strip()]
    patient_id = "unknown"
    patient_name = ""
    report_id = "oru-1"
    observations: List[Dict[str, Any]] = []
    obs_refs: List[Dict[str, str]] = []
    has_panic = False

    for idx, seg in enumerate(lines):
        fields = seg.split("|")
        tag = fields[0]
        if tag == "PID":
            patient_id = (fields[3].split("^")[0] if len(fields) > 3 and fields[3] else "unknown")
            if len(fields) > 5 and fields[5]:
                parts = fields[5].split("^")
                patient_name = " ".join(p for p in [parts[1] if len(parts) > 1 else "", parts[0]] if p).strip()
        elif tag == "OBR":
            if len(fields) > 3 and fields[3]:
                report_id = fields[3].split("^")[0]
        elif tag == "OBX":
            obs_id_field = fields[3] if len(fields) > 3 else ""
            code = obs_id_field.split("^")[0]
            raw_val = fields[5] if len(fields) > 5 else "0"
            raw_unit = (fields[6].split("^")[0] if len(fields) > 6 and fields[6] else "")
            obs_res_id = f"obs-{idx}"
            entry: Dict[str, Any] = {
                "resourceType": "Observation",
                "id": obs_res_id,
                "status": "final",
                "category": [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/observation-category", "code": "laboratory"}]}],
                "code": {"coding": [{"system": "http://loinc.org", "code": code}]},
                "subject": {"reference": f"Patient/{patient_id}"},
                "valueQuantity": {"value": float(_dec(raw_val)), "unit": raw_unit, "system": "http://unitsofmeasure.org", "code": raw_unit},
            }
            if code in ANALYTES:
                triage = evaluate_lab_value(code, raw_val, raw_unit or None)
                entry["code"]["coding"][0]["display"] = ANALYTES[code]["name_en"]
                entry["interpretation"] = [{"coding": [{"system": "http://terminology.hl7.org/CodeSystem/v3-ObservationInterpretation", "code": triage["fhir_interpretation"]}]}]
                entry["note"] = [{"text": triage["summary_en"]}, {"text": triage["summary_ar"]}]
                if triage["is_critical_panic"]:
                    has_panic = True
            observations.append(entry)
            obs_refs.append({"reference": f"Observation/{obs_res_id}"})

    entries: List[Dict[str, Any]] = [
        {
            "resource": {
                "resourceType": "Patient",
                "id": patient_id,
                "name": [{"text": patient_name}] if patient_name else [],
            }
        }
    ]
    for ob in observations:
        entries.append({"resource": ob})
    entries.append(
        {
            "resource": {
                "resourceType": "DiagnosticReport",
                "id": report_id,
                "status": "final",
                "subject": {"reference": f"Patient/{patient_id}"},
                "result": obs_refs,
                "extension": [{"url": "https://nbra.in/fhir/StructureDefinition/critical-panic-flag", "valueBoolean": has_panic}],
            }
        }
    )
    return {"resourceType": "Bundle", "type": "collection", "entry": entries}

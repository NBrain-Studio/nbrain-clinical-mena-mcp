"""nbrain-mena-telecom-e164: 18-Arab-Country ITU-T E.164 Numbering Plan, Carrier Allocation,
3GPP TS 23.038 GSM-7 vs UCS-2 SMS Cost Optimizer, Saudi CST / UAE TDRA / Egypt NTRA Compliance
& Meta WhatsApp Cloud API v21.0 HSM Template Linter.

Engineered by Eng. Nadeem Mohamed Badr El-Din (https://nadeembadr.com) at NBrain (https://nbra.in).
"""
from __future__ import annotations

import math
import re
from typing import Any, Dict, List, Optional

__all__ = [
    "PLANS",
    "parse_mena_phone",
    "sms_segment_metrics",
    "sanitize_for_gsm7",
    "validate_sms_compliance",
    "validate_whatsapp_hsm_template",
]

PLANS: Dict[str, Dict[str, Any]] = {
  "EG": {
    "cc": "20",
    "nsn_len": [
      10
    ],
    "mobile_prefixes": {
      "10": "Vodafone Egypt",
      "11": "e& Egypt",
      "12": "Orange Egypt",
      "15": "WE (Telecom Egypt)"
    }
  },
  "SA": {
    "cc": "966",
    "nsn_len": [
      9,
      10
    ],
    "mobile_prefixes": {
      "50": "STC",
      "53": "STC",
      "55": "STC",
      "54": "Mobily",
      "56": "Mobily",
      "58": "Zain KSA",
      "59": "Zain KSA",
      "57": "MVNO (Virgin/Lebara/Salam)"
    }
  },
  "AE": {
    "cc": "971",
    "nsn_len": [
      9
    ],
    "mobile_prefixes": {
      "50": "e& UAE",
      "54": "e& UAE",
      "56": "e& UAE",
      "52": "du",
      "55": "du",
      "58": "du"
    }
  },
  "KW": {
    "cc": "965",
    "nsn_len": [
      8
    ],
    "mobile_prefixes": {
      "5": "VIVA/STC KW",
      "6": "Ooredoo KW",
      "9": "Zain KW",
      "41": "Virgin KW"
    }
  },
  "QA": {
    "cc": "974",
    "nsn_len": [
      8
    ],
    "mobile_prefixes": {
      "3": "Ooredoo/Vodafone QA",
      "5": "Ooredoo QA",
      "6": "Ooredoo QA",
      "7": "Vodafone QA"
    }
  },
  "BH": {
    "cc": "973",
    "nsn_len": [
      8
    ],
    "mobile_prefixes": {
      "3": "Batelco/Zain/STC BH",
      "6": "STC/Zain BH"
    }
  },
  "OM": {
    "cc": "968",
    "nsn_len": [
      8
    ],
    "mobile_prefixes": {
      "7": "Vodafone/Ooredoo OM",
      "9": "Omantel/Ooredoo OM"
    }
  },
  "JO": {
    "cc": "962",
    "nsn_len": [
      9
    ],
    "mobile_prefixes": {
      "77": "Orange JO",
      "78": "Umniah JO",
      "79": "Zain JO"
    }
  },
  "LB": {
    "cc": "961",
    "nsn_len": [
      7,
      8
    ],
    "mobile_prefixes": {
      "3": "Alfa/Touch",
      "70": "Alfa/Touch",
      "71": "Alfa/Touch",
      "76": "Alfa/Touch",
      "78": "Touch",
      "79": "Alfa",
      "81": "Alfa/Touch"
    }
  },
  "IQ": {
    "cc": "964",
    "nsn_len": [
      10
    ],
    "mobile_prefixes": {
      "75": "Korek",
      "77": "AsiaCell",
      "78": "Zain IQ",
      "79": "Zain IQ"
    }
  },
  "PS": {
    "cc": "970",
    "nsn_len": [
      9
    ],
    "mobile_prefixes": {
      "59": "Jawwal",
      "56": "Ooredoo PS"
    }
  },
  "MA": {
    "cc": "212",
    "nsn_len": [
      9
    ],
    "mobile_prefixes": {
      "6": "Maroc Telecom/Orange/inwi",
      "7": "Maroc Telecom/Orange/inwi"
    }
  },
  "TN": {
    "cc": "216",
    "nsn_len": [
      8
    ],
    "mobile_prefixes": {
      "2": "Ooredoo TN",
      "4": "Tunisie Telecom",
      "5": "Orange TN",
      "9": "Tunisie Telecom"
    }
  },
  "DZ": {
    "cc": "213",
    "nsn_len": [
      9
    ],
    "mobile_prefixes": {
      "5": "Ooredoo DZ",
      "6": "Mobilis",
      "7": "Djezzy"
    }
  },
  "LY": {
    "cc": "218",
    "nsn_len": [
      9
    ],
    "mobile_prefixes": {
      "91": "Al-Madar",
      "92": "Libyana",
      "93": "Al-Madar",
      "94": "Libyana"
    }
  },
  "SD": {
    "cc": "249",
    "nsn_len": [
      9
    ],
    "mobile_prefixes": {
      "91": "Zain SD",
      "92": "MTN SD",
      "96": "Zain SD",
      "12": "Sudani"
    }
  },
  "YE": {
    "cc": "967",
    "nsn_len": [
      9
    ],
    "mobile_prefixes": {
      "70": "Y Telecom",
      "71": "Sabafon",
      "73": "YOU",
      "77": "Yemen Mobile",
      "78": "Yemen Mobile"
    }
  },
  "MR": {
    "cc": "222",
    "nsn_len": [
      8
    ],
    "mobile_prefixes": {
      "2": "Chinguitel",
      "3": "Mattel",
      "4": "Mauritel"
    }
  }
}
_CC_SORTED = sorted(((v["cc"], k) for k, v in PLANS.items()), key=lambda x: -len(x[0]))
_AR_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")

# 3GPP TS 23.038 GSM 03.38 Basic Character Set + Extension Table (2 septets each)
_GSM7_BASIC = set(
    "@£$¥èéùìòÇ\nØø\rÅåΔ_ΦΓΛΩΠΨΣΘΞ !\"#¤%&'()*+,-./0123456789:;<=>?"
    "¡ABCDEFGHIJKLMNOPQRSTUVWXYZÄÖÑÜ§¿abcdefghijklmnopqrstuvwxyzäöñüà"
)
_GSM7_EXT = set("^{}\\[~]|€\f")

_PUNCT_MAP = {
    "\u2018": "'", "\u2019": "'", "\u201C": '"', "\u201D": '"',
    "\u2013": "-", "\u2014": "-", "\u2026": "...", "\u00A0": " ",
    "\u200B": "", "\u200C": "", "\u200D": "", "\u200E": "", "\u200F": "",
}


def parse_mena_phone(raw_phone: str, default_country: Optional[str] = None) -> Dict[str, Any]:
    """Normalizes Arabic/Latin MENA phone inputs (including +966(0)5... and 0020(0)10...) to ITU-T E.164."""
    s = str(raw_phone or "").translate(_AR_DIGITS)
    s = re.sub(r"[\s\-().]+", "", s)
    if s.startswith("00"):
        s = "+" + s[2:]

    country = None
    nsn = ""
    if s.startswith("+"):
        digits = s[1:]
        if not digits.isdigit():
            return {"valid": False, "error": "Non-digit characters in phone number"}
        for cc, iso in _CC_SORTED:
            if digits.startswith(cc):
                country = iso
                nsn = digits[len(cc):]
                break
        if country is None:
            return {"valid": False, "error": "Unsupported international country calling code"}
        # Strip accidental domestic trunk 0 after country code (e.g. +966050... or +20010...)
        if nsn.startswith("0"):
            nsn = nsn[1:]
    else:
        if not s.isdigit() or not default_country:
            return {"valid": False, "error": "Missing '+' prefix and no default_country specified"}
        country = default_country.strip().upper()
        if country not in PLANS:
            return {"valid": False, "error": f"Unsupported country: {country}"}
        cc = PLANS[country]["cc"]
        if s.startswith(cc) and len(s) - len(cc) in PLANS[country]["nsn_len"]:
            nsn = s[len(cc):]
        elif s.startswith("0"):
            nsn = s[1:]
        else:
            nsn = s

    plan = PLANS[country]
    cc = plan["cc"]
    # Special Saudi service numbers: 9200xxxxx (9d) & 800xxxxxxx (10d)
    if country == "SA" and nsn.startswith("9200") and len(nsn) == 9:
        return {"valid": True, "e164": f"+{cc}{nsn}", "country": "SA", "nsn": nsn, "type": "SERVICE_UNIFIED", "carrier": "Saudi Unified 9200"}
    if country == "SA" and nsn.startswith("800") and len(nsn) == 10:
        return {"valid": True, "e164": f"+{cc}{nsn}", "country": "SA", "nsn": nsn, "type": "TOLL_FREE", "carrier": "Saudi Toll-Free 800"}
    if country == "AE" and nsn.startswith("800") and 6 <= len(nsn) <= 10:
        return {"valid": True, "e164": f"+{cc}{nsn}", "country": "AE", "nsn": nsn, "type": "TOLL_FREE", "carrier": "UAE Toll-Free 800"}

    if len(nsn) not in plan["nsn_len"]:
        return {"valid": False, "country": country, "nsn": nsn, "error": "Invalid National Significant Number length"}

    carrier = None
    for pfx in sorted(plan["mobile_prefixes"].keys(), key=lambda x: -len(x)):
        if nsn.startswith(pfx):
            carrier = plan["mobile_prefixes"][pfx]
            break
    if carrier is None:
        return {"valid": False, "country": country, "nsn": nsn, "error": "Unallocated mobile prefix"}

    return {
        "valid": True,
        "e164": f"+{cc}{nsn}",
        "country": country,
        "country_code": cc,
        "nsn": nsn,
        "type": "MOBILE",
        "carrier": carrier,
    }


def sms_segment_metrics(text: str) -> Dict[str, Any]:
    """Calculates exact 3GPP TS 23.038 GSM-7 (160/153 septets) vs UCS-2 (70/67 UTF-16 code units) billing segments."""
    if text == "":
        return {"encoding": "GSM-7", "units": 0, "segments": 0, "per_segment_limit": 160, "non_gsm7_chars": []}

    non_gsm: List[str] = []
    septets = 0
    for ch in text:
        if ch in _GSM7_BASIC:
            septets += 1
        elif ch in _GSM7_EXT:
            septets += 2
        else:
            if ch not in non_gsm:
                non_gsm.append(ch)

    if not non_gsm:
        segs = 1 if septets <= 160 else math.ceil(septets / 153)
        limit = 160 if segs == 1 else 153
        return {"encoding": "GSM-7", "units": septets, "segments": segs, "per_segment_limit": limit, "non_gsm7_chars": []}

    # UCS-2 uses 16-bit UTF-16 code units (astral emojis = 2 code units)
    utf16_units = len(text.encode("utf-16-be")) // 2
    segs = 1 if utf16_units <= 70 else math.ceil(utf16_units / 67)
    limit = 70 if segs == 1 else 67
    return {"encoding": "UCS-2", "units": utf16_units, "segments": segs, "per_segment_limit": limit, "non_gsm7_chars": non_gsm}


def sanitize_for_gsm7(text: str) -> Dict[str, Any]:
    """Replaces invisible Unicode & smart typography culprits to rescue English OTP/transactional SMS back to GSM-7."""
    before = sms_segment_metrics(text)
    cleaned = "".join(_PUNCT_MAP.get(ch, ch) for ch in text)
    after = sms_segment_metrics(cleaned)
    saved = max(0, before["segments"] - after["segments"])
    return {
        "sanitized_text": cleaned,
        "before_encoding": before["encoding"],
        "after_encoding": after["encoding"],
        "before_segments": before["segments"],
        "after_segments": after["segments"],
        "segments_saved": saved,
    }


def validate_sms_compliance(sender_id: str, country: str, is_promotional: bool = False, local_hour_24: int = 12) -> Dict[str, Any]:
    """Validates Saudi CST (CITC), UAE TDRA & Egypt NTRA alphanumeric Sender-ID & promotional quiet hours."""
    sid = str(sender_id or "").strip()
    cc = country.strip().upper()
    issues: List[str] = []
    if not (3 <= len(sid) <= 11):
        issues.append("Alphanumeric Sender-ID must be 3 to 11 characters")
    if not re.fullmatch(r"[A-Za-z0-9\- ]+", sid) or sid.isdigit():
        issues.append("Sender-ID must contain ASCII letters/digits/hyphens and not be purely numeric")
    if is_promotional:
        if cc in ("SA", "AE") and not sid.upper().endswith("-AD"):
            issues.append(f"{cc} telecom regulator mandates '-AD' suffix on promotional Sender-IDs")
        if not (7 <= int(local_hour_24) < 22):
            issues.append("Promotional SMS outside permitted local window (07:00-22:00)")
    return {"compliant": len(issues) == 0, "sender_id": sid, "country": cc, "issues": issues}


def validate_whatsapp_hsm_template(body_text: str) -> Dict[str, Any]:
    """Validates Meta WhatsApp Cloud API v21.0 HSM body placeholder rules ({{1}}..{{N}}, no gaps, no edge/adjacent vars)."""
    issues: List[str] = []
    body = str(body_text or "").strip()
    if len(body) > 1024:
        issues.append("Body exceeds 1024 characters")
    nums = [int(m) for m in re.findall(r"\{\{(\d+)\}\}", body)]
    if nums:
        unique_sorted = sorted(set(nums))
        expected = list(range(1, len(unique_sorted) + 1))
        if unique_sorted != expected:
            issues.append(f"Placeholders must be sequential starting at {{{{1}}}}; found {unique_sorted}")
        if re.search(r"\{\{\d+\}\}\s*\{\{\d+\}\}", body):
            issues.append("Adjacent placeholders without intervening words are rejected by Meta v21.0")
        if re.match(r"^\{\{\d+\}\}", body) or re.search(r"\{\{\d+\}\}$", body):
            issues.append("Template body cannot start or end directly with a variable placeholder")
    return {"valid": len(issues) == 0, "variable_count": len(set(nums)), "issues": issues}

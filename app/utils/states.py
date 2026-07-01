"""
GST state code mapping.
Every GSTIN's first 2 digits = state code (official GST state codes, not ISO/census codes).
This is also how place of supply and interstate/intrastate is determined officially.
"""

STATE_CODES = {
    "01": "Jammu and Kashmir", "02": "Himachal Pradesh", "03": "Punjab",
    "04": "Chandigarh", "05": "Uttarakhand", "06": "Haryana", "07": "Delhi",
    "08": "Rajasthan", "09": "Uttar Pradesh", "10": "Bihar", "11": "Sikkim",
    "12": "Arunachal Pradesh", "13": "Nagaland", "14": "Manipur", "15": "Mizoram",
    "16": "Tripura", "17": "Meghalaya", "18": "Assam", "19": "West Bengal",
    "20": "Jharkhand", "21": "Odisha", "22": "Chattisgarh", "23": "Madhya Pradesh",
    "24": "Gujarat", "25": "Daman and Diu", "26": "Dadra and Nagar Haveli",
    "27": "Maharashtra", "28": "Andhra Pradesh (Old)", "29": "Karnataka",
    "30": "Goa", "31": "Lakshadweep", "32": "Kerala", "33": "Tamil Nadu",
    "34": "Puducherry", "35": "Andaman and Nicobar Islands", "36": "Telangana",
    "37": "Andhra Pradesh", "38": "Ladakh",
}

# PIN code first-digit/range to state — used to auto-suggest place of supply
# when only a PIN code is available (not exhaustive at full precision, but
# matches the standard first-2-digit PIN zone mapping used for this purpose)
PIN_PREFIX_TO_STATE = {
    "11": "Delhi", "12": "Haryana", "13": "Haryana", "14": "Punjab",
    "15": "Punjab", "16": "Punjab", "17": "Himachal Pradesh",
    "18": "Jammu and Kashmir", "19": "Jammu and Kashmir",
    "20": "Uttar Pradesh", "21": "Uttar Pradesh", "22": "Uttar Pradesh",
    "23": "Uttar Pradesh", "24": "Uttar Pradesh", "25": "Uttar Pradesh",
    "26": "Uttar Pradesh", "27": "Uttar Pradesh", "28": "Uttar Pradesh",
    "30": "Rajasthan", "31": "Rajasthan", "32": "Rajasthan", "33": "Rajasthan",
    "34": "Rajasthan", "36": "Gujarat", "37": "Gujarat", "38": "Gujarat",
    "39": "Gujarat", "40": "Maharashtra", "41": "Maharashtra", "42": "Maharashtra",
    "43": "Maharashtra", "44": "Maharashtra", "45": "Madhya Pradesh",
    "46": "Madhya Pradesh", "47": "Madhya Pradesh", "48": "Madhya Pradesh",
    "49": "Chattisgarh", "50": "Telangana", "51": "Telangana",
    "52": "Andhra Pradesh", "53": "Andhra Pradesh", "56": "Karnataka",
    "57": "Karnataka", "58": "Karnataka", "59": "Karnataka",
    "60": "Tamil Nadu", "61": "Tamil Nadu", "62": "Tamil Nadu", "63": "Tamil Nadu",
    "64": "Tamil Nadu", "67": "Kerala", "68": "Kerala", "69": "Kerala",
    "70": "West Bengal", "71": "West Bengal", "72": "West Bengal", "73": "West Bengal",
    "74": "West Bengal", "75": "Odisha", "76": "Odisha", "77": "Odisha",
    "78": "Assam", "79": "Assam", "80": "Bihar", "81": "Bihar", "82": "Bihar",
    "83": "Jharkhand", "84": "Jharkhand", "85": "Jharkhand",
}


def get_state_from_gstin(gstin: str) -> str:
    """Extract state name from GSTIN's first 2-digit state code."""
    code = gstin[:2]
    return STATE_CODES.get(code, "Unknown")


def get_state_code_from_gstin(gstin: str) -> str:
    return gstin[:2]


def is_interstate_transaction(seller_gstin: str, buyer_gstin: str) -> bool:
    """
    Official rule: transaction is interstate if seller's state code
    differs from the place of supply's state code (here approximated
    by buyer's GSTIN state code, the common case for B2B).
    """
    return get_state_code_from_gstin(seller_gstin) != get_state_code_from_gstin(buyer_gstin)


def get_state_from_pin(pin_code: str) -> str:
    """Best-effort state lookup from a 6-digit PIN code, for auto-populating place of supply."""
    prefix = pin_code[:2]
    return PIN_PREFIX_TO_STATE.get(prefix, "Unknown")

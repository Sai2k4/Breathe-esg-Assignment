import pandas as pd
from datetime import datetime


UNIT_MAP = {
    "L": "litre",
    "l": "litre",
    "litre": "litre",
    "liter": "litre",
    "kWh": "kWh",
    "KWH": "kWh",
    "km": "km",
    "KM": "km",
    "night": "night",
    "nights": "night",
}


EMISSION_FACTORS = {
    "diesel": 2.68,
    "petrol": 2.31,
    "electricity": 0.82,
    "flight": 0.15,
    "hotel": 25.0,
    "ground_transport": 0.12,
}


def parse_date(value):
    if pd.isna(value) or str(value).strip() == "":
        return None

    value = str(value).strip()

    formats = [
        "%Y-%m-%d",
        "%d.%m.%Y",
        "%d/%m/%Y",
        "%m/%d/%Y",
    ]

    for fmt in formats:
        try:
            return datetime.strptime(value, fmt).date()
        except ValueError:
            pass

    return None


def normalize_unit(unit):
    if unit is None:
        return ""

    unit = str(unit).strip()
    return UNIT_MAP.get(unit, "")


def make_warning(date, quantity, normalized_unit, extra_missing=False):
    warnings = []

    if date is None:
        warnings.append("Missing or invalid date")

    if quantity is None:
        warnings.append("Missing quantity")
    elif quantity < 0:
        warnings.append("Negative quantity")
    elif quantity > 100000:
        warnings.append("Unusually high quantity")

    if not normalized_unit:
        warnings.append("Unknown unit")

    if extra_missing:
        warnings.append("Missing lookup field such as plant/site/airport")

    return "; ".join(warnings)


def safe_float(value):
    try:
        if pd.isna(value) or str(value).strip() == "":
            return None
        return float(value)
    except Exception:
        return None


def parse_sap_csv(file):
    df = pd.read_csv(file)
    records = []

    for _, row in df.iterrows():
        raw = row.to_dict()

        date = parse_date(raw.get("Belegdatum"))
        plant = raw.get("Werks")
        material = str(raw.get("Material", "")).lower()
        text = str(raw.get("Kurztext", "")).lower()

        quantity = safe_float(raw.get("Menge"))
        unit_original = raw.get("ME")
        unit_normalized = normalize_unit(unit_original)

        if "diesel" in material or "diesel" in text:
            category = "diesel"
            factor = EMISSION_FACTORS["diesel"]
        elif "petrol" in material or "petrol" in text:
            category = "petrol"
            factor = EMISSION_FACTORS["petrol"]
        else:
            category = "fuel"
            factor = None

        normalized_quantity = quantity
        co2e = quantity * factor if quantity is not None and factor is not None else None

        warning = make_warning(
            date=date,
            quantity=quantity,
            normalized_unit=unit_normalized,
            extra_missing=not bool(plant),
        )

        records.append({
            "source_type": "SAP",
            "scope": "SCOPE_1",
            "category": category,
            "activity_date": date,
            "quantity": quantity,
            "unit_original": str(unit_original),
            "unit_normalized": unit_normalized,
            "normalized_quantity": normalized_quantity,
            "emission_factor": factor,
            "co2e": co2e,
            "status": "FLAGGED" if warning else "PENDING",
            "warning": warning,
            "raw_payload": raw,
        })

    return records


def parse_utility_csv(file):
    df = pd.read_csv(file)
    records = []

    for _, row in df.iterrows():
        raw = row.to_dict()

        date = parse_date(raw.get("billing_end"))
        site = raw.get("site")

        quantity = safe_float(raw.get("usage"))
        unit_original = raw.get("unit")
        unit_normalized = normalize_unit(unit_original)

        category = "electricity"
        factor = EMISSION_FACTORS["electricity"]

        normalized_quantity = quantity
        co2e = quantity * factor if quantity is not None else None

        warning = make_warning(
            date=date,
            quantity=quantity,
            normalized_unit=unit_normalized,
            extra_missing=not bool(site),
        )

        records.append({
            "source_type": "UTILITY",
            "scope": "SCOPE_2",
            "category": category,
            "activity_date": date,
            "quantity": quantity,
            "unit_original": str(unit_original),
            "unit_normalized": unit_normalized,
            "normalized_quantity": normalized_quantity,
            "emission_factor": factor,
            "co2e": co2e,
            "status": "FLAGGED" if warning else "PENDING",
            "warning": warning,
            "raw_payload": raw,
        })

    return records


def parse_travel_csv(file):
    df = pd.read_csv(file)
    records = []

    for _, row in df.iterrows():
        raw = row.to_dict()

        travel_type = str(raw.get("type", "")).lower()
        date = parse_date(raw.get("start_date"))

        if travel_type == "hotel":
            quantity = safe_float(raw.get("nights"))
            unit_original = "nights"
            category = "hotel"
            factor = EMISSION_FACTORS["hotel"]
        elif travel_type == "flight":
            quantity = safe_float(raw.get("distance_km"))
            unit_original = "km"
            category = "flight"
            factor = EMISSION_FACTORS["flight"]
        else:
            quantity = safe_float(raw.get("distance_km"))
            unit_original = "km"
            category = "ground_transport"
            factor = EMISSION_FACTORS["ground_transport"]

        unit_normalized = normalize_unit(unit_original)
        normalized_quantity = quantity
        co2e = quantity * factor if quantity is not None else None

        origin = raw.get("origin")
        destination = raw.get("destination")

        warning = make_warning(
            date=date,
            quantity=quantity,
            normalized_unit=unit_normalized,
            extra_missing=travel_type == "flight" and (not origin or not destination),
        )

        records.append({
            "source_type": "TRAVEL",
            "scope": "SCOPE_3",
            "category": category,
            "activity_date": date,
            "quantity": quantity,
            "unit_original": str(unit_original),
            "unit_normalized": unit_normalized,
            "normalized_quantity": normalized_quantity,
            "emission_factor": factor,
            "co2e": co2e,
            "status": "FLAGGED" if warning else "PENDING",
            "warning": warning,
            "raw_payload": raw,
        })

    return records
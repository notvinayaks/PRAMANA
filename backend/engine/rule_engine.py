from typing import Dict, Tuple, List
from engine.models import NormalizedEvidenceItem

def evaluate_rules(evidence: Dict[str, NormalizedEvidenceItem]) -> Tuple[bool, bool, bool, bool, List[str]]:
    feedback = []
    
    # Rule 6: Mandatory Declarations Presence
    rule_6_compliant = True
    mandatory_fields = ["mrp", "net_quantity", "manufacturer", "month_of_packing", "consumer_care"]
    for field in mandatory_fields:
        if field not in evidence or not evidence[field]:
            rule_6_compliant = False
            feedback.append(f"Violation (Rule 6): Missing mandatory declaration: {field}")
            
    # Rule 13: Unit Symbols
    rule_13_compliant = True
    allowed_units = ["g", "kg", "ml", "l", "N"]
    net_qty = evidence.get("net_quantity")
    if net_qty and net_qty.statutory_unit:
        if net_qty.statutory_unit not in allowed_units:
            rule_13_compliant = False
            feedback.append(f"Violation (Rule 13): Illegal unit symbol '{net_qty.statutory_unit}'. Allowed: {allowed_units}")
            
    # Rule 5 / 6(1)(da): Unit Sale Price (USP) Math
    rule_5_compliant = True
    usp = evidence.get("unit_sale_price")
    mrp = evidence.get("mrp")
    
    if usp and mrp and net_qty and mrp.numeric_value and net_qty.numeric_value:
        calculated_usp = round(mrp.numeric_value / net_qty.numeric_value, 2)
        declared_usp = usp.numeric_value
        if abs(calculated_usp - declared_usp) > 0.01:
            rule_5_compliant = False
            feedback.append(f"Violation (Rule 5): Declared USP ({declared_usp}) does not match calculated USP ({calculated_usp})")

    # Rule 7: Font Size Analysis
    rule_7_compliant = True
    for key, item in evidence.items():
        if item.measured_font_height_mm and item.measured_font_height_mm < 1.0:
            rule_7_compliant = False
            feedback.append(f"Violation (Rule 7): '{key}' font height is {item.measured_font_height_mm}mm (Statutory Minimum: 1.0mm)")
            
    return rule_6_compliant, rule_13_compliant, rule_5_compliant, rule_7_compliant, feedback

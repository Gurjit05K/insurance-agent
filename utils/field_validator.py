from typing import Dict, List, Tuple
import re

class FieldValidator:
    def __init__(self, required_fields: List[str]):
        self.required_fields = required_fields
    
    def validate_fields(self, extracted_data: Dict) -> Tuple[Dict, List[str]]:
        """
        Validate extracted fields and identify missing ones
        
        Returns:
            Tuple of (validated_data, missing_fields)
        """
        validated = {}
        missing = []
        
        for field in self.required_fields:
            value = extracted_data.get(field)
            if not value or str(value).strip() == '':
                missing.append(field)
            else:
                validated[field] = value
        
        # Add non-required fields that exist
        for key, value in extracted_data.items():
            if key not in validated:
                if value and str(value).strip() != '':
                    validated[key] = value
        
        return validated, missing
    
    def check_data_quality(self, data: Dict) -> List[str]:
        """Check for data quality issues"""
        issues = []
        
        # Check VIN format
        if 'vin' in data:
            vin = str(data['vin']).upper().replace(' ', '')
            if len(vin) != 17:
                issues.append(f"VIN should be 17 characters, got {len(vin)}")
            elif not re.match(r'^[A-HJ-NPR-Z0-9]{17}$', vin):
                issues.append(f"Invalid VIN format: {vin}")
        
        # Check date format
        if 'date_of_loss' in data:
            date_str = str(data['date_of_loss'])
            if not re.match(r'\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4}', date_str):
                issues.append(f"Date format may be incorrect: {date_str}")
        
        # Check estimate amount
        if 'estimate_amount' in data:
            try:
                amount = float(data['estimate_amount'])
                if amount < 0:
                    issues.append(f"Negative estimate amount: {amount}")
                elif amount > 1000000:  # Unrealistically high
                    issues.append(f"Unusually high estimate: ${amount:,.2f}")
            except:
                issues.append(f"Invalid estimate amount format: {data['estimate_amount']}")
        
        return issues
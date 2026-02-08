import re
from typing import Dict

class PDFParser:
    def parse_acord_form(self, pdf_path: str) -> Dict:
        """Parse ACORD automobile loss notice form from PDF or text file"""
        data = {}
        
        # Read file content
        try:
            # Try as text file first
            with open(pdf_path, 'r', encoding='utf-8') as f:
                text = f.read()
        except UnicodeDecodeError:
            # If it's a PDF or binary file
            try:
                with open(pdf_path, 'rb') as f:
                    content = f.read()
                    text = content.decode('latin-1', errors='ignore')
            except Exception as e:
                print(f"Error reading file: {e}")
                text = ""
        
        # Extract fields using comprehensive regex patterns
        patterns = [
            # Policy Information
            (r'POLICY\s*(?:NO\.?|NUMBER|#)[:.]?\s*([A-Z0-9\-]+)', 'policy_number'),
            (r'NAME\s*(?:OF\s*)?INSURED[:.]?\s*([^\n]{3,50})', 'policyholder_name'),
            
            # Incident Information
            (r'DATE\s*(?:OF\s*)?LOSS[:.]?\s*(\d{1,2}[/\-]\d{1,2}[/\-]\d{2,4})', 'date_of_loss'),
            (r'TIME\s*(?:OF\s*)?LOSS[:.]?\s*(\d{1,2}:\d{2}\s*[AP]M?)', 'time_of_loss'),
            (r'LOCATION\s*(?:OF\s*)?LOSS[:.]?\s*([^\n]{5,100})', 'location_of_loss'),
            
            # Vehicle Information
            (r'V\.?I\.?N\.?[:.]?\s*([A-HJ-NPR-Z0-9]{17})', 'vin'),
            (r'YEAR[:.]?\s*(\d{4})', 'vehicle_year'),
            (r'MAKE[:.]?\s*([A-Z][^\n]{0,20})', 'vehicle_make'),
            (r'MODEL[:.]?\s*([^\n]{1,30})', 'vehicle_model'),
            (r'PLATE\s*(?:NO\.?|NUMBER)[:.]?\s*([A-Z0-9\-]+)', 'plate_number'),
            
            # Damage and Estimate
            (r'ESTIMATE\s*(?:AMOUNT)?[:.]?\s*\$?\s*([\d,]+\.?\d*)', 'estimate_amount'),
            (r'DAMAGE\s*ESTIMATE[:.]?\s*\$?\s*([\d,]+\.?\d*)', 'estimate_amount'),
            
            # Description
            (r'DESCRIPTION\s*(?:OF\s*)?(?:ACCIDENT|LOSS)[:.]?\s*([^\n]{10,500})', 'description'),
            (r'DESCRIBE\s*(?:ACCIDENT|LOSS)[:.]?\s*([^\n]{10,500})', 'description'),
            
            # Contact Information
            (r'CONTACT\s*NAME[:.]?\s*([^\n]{3,50})', 'contact_name'),
            (r'PHONE\s*(?:NO\.?|NUMBER)?[:.]?\s*([\(\)\d\- ]{7,20})', 'contact_phone'),
            (r'E-?MAIL[:.]?\s*([^\n]{3,50})', 'contact_email'),
            
            # Driver Information
            (r'DRIVER\'?S?\s*NAME[:.]?\s*([^\n]{3,50})', 'driver_name'),
            (r'DRIVER\'?S?\s*LICENSE[:.]?\s*([A-Z0-9\-]+)', 'driver_license'),
            
            # Child Seat Information
            (r'WAS\s*A\s*STANDARD\s*CHILD\s*PASSENGER\s*RESTRAINT\s*SYSTEM.*?[?]\s*([YN])', 'child_seat_installed'),
            (r'WAS\s*THE\s*CHILD\s*PASSENGER\s*RESTRAINT\s*SYSTEM.*?[?]\s*([YN])', 'child_seat_in_use'),
            (r'DID\s*THE\s*CHILD\s*PASSENGER\s*RESTRAINT\s*SYSTEM.*?[?]\s*([YN])', 'child_seat_damaged'),
        ]
        
        for pattern, field in patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
            if match:
                value = match.group(1).strip()
                if value and value != '':
                    data[field] = value
        
        # Clean numeric fields
        if 'estimate_amount' in data:
            try:
                data['estimate_amount'] = float(str(data['estimate_amount']).replace('$', '').replace(',', ''))
            except:
                data['estimate_amount'] = 0.0
        
        # Standardize Y/N answers
        for key in ['child_seat_installed', 'child_seat_in_use', 'child_seat_damaged']:
            if key in data:
                val = str(data[key]).upper().strip()
                data[key] = 'Y' if val.startswith('Y') else 'N' if val.startswith('N') else val
        
        return data
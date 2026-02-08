from typing import Dict, Any, List
from utils.pdf_parser import PDFParser
from utils.field_validator import FieldValidator

class ClaimsExtractor:
    """Main agent for extracting claims data from FNOL documents"""
    
    def __init__(self, config):
        self.config = config
        self.pdf_parser = PDFParser()
        self.validator = FieldValidator(config.REQUIRED_FIELDS)
    
    def extract_from_pdf(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract data from a single FNOL document
        
        Args:
            pdf_path: Path to the PDF or text file
            
        Returns:
            Dictionary with extracted data
        """
        # Parse PDF/text file
        extracted_data = self.pdf_parser.parse_acord_form(pdf_path)
        
        # Validate fields
        validated_data, missing_fields = self.validator.validate_fields(extracted_data)
        
        # Check for data quality issues
        data_issues = self.validator.check_data_quality(validated_data)
        
        # Determine claim type
        claim_type = self._determine_claim_type(validated_data)
        
        # Check for attachments
        has_attachments = self._check_for_attachments(validated_data)
        
        # Prepare result
        result = {
            "extracted_fields": validated_data,
            "missing_fields": missing_fields,
            "data_issues": data_issues,
            "claim_type": claim_type,
            "has_attachments": has_attachments,
            "total_fields_extracted": len(validated_data),
            "completion_percentage": self._calculate_completion(validated_data)
        }
        
        return result
    
    def _determine_claim_type(self, data: Dict) -> str:
        """Determine the type of claim based on description"""
        description = data.get('description', '').lower()
        
        # Check for injury claims
        injury_keywords = self.config.INJURY_KEYWORDS
        for keyword in injury_keywords:
            if keyword in description:
                return "injury"
        
        # Check for theft
        if 'stolen' in description or 'theft' in description or 'burglary' in description:
            return "theft"
        
        # Check for vandalism
        vandalism_keywords = ['vandalism', 'vandalized', 'keyed', 'broken window', 'graffiti']
        for keyword in vandalism_keywords:
            if keyword in description:
                return "vandalism"
        
        # Check for fire
        if 'fire' in description or 'burned' in description or 'arson' in description:
            return "fire"
        
        # Check for weather damage
        weather_keywords = ['hail', 'flood', 'storm', 'lightning', 'tree fell']
        for keyword in weather_keywords:
            if keyword in description:
                return "weather"
        
        # Default to collision
        return "collision"
    
    def _check_for_attachments(self, data: Dict) -> bool:
        """Check if document mentions attachments"""
        description = data.get('description', '')
        # Simple check - if description mentions attachments
        attachment_keywords = ['attachment', 'attached', 'photo', 'picture', 'document', 'report']
        return any(keyword in description.lower() for keyword in attachment_keywords)
    
    def _calculate_completion(self, data: Dict) -> float:
        """Calculate percentage of required fields completed"""
        total_required = len(self.config.REQUIRED_FIELDS)
        completed = 0
        
        for field in self.config.REQUIRED_FIELDS:
            if field in data and data[field]:
                completed += 1
        
        return round((completed / total_required) * 100, 1)
    
    def batch_extract(self, file_paths: List[str]) -> List[Dict]:
        """Process multiple documents"""
        results = []
        for file_path in file_paths:
            try:
                result = self.extract_from_pdf(file_path)
                results.append(result)
            except Exception as e:
                results.append({
                    "error": str(e),
                    "file": file_path,
                    "status": "failed"
                })
        
        return results
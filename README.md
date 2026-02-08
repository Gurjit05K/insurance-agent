# Autonomous Insurance Claims Processing Agent

## 📋 Overview
An intelligent agent that automates the processing of First Notice of Loss (FNOL) documents in insurance claims. The system extracts key information, validates data, classifies claims, and routes them to appropriate workflows.

## ✨ Features
- **Document Processing**: Extracts structured data from ACORD forms (PDF/TXT)
- **Intelligent Extraction**: Uses regex patterns to identify key fields
- **Field Validation**: Identifies missing/inconsistent data
- **Claim Classification**: Auto-detects claim types (injury, theft, collision, etc.)
- **Smart Routing**: Applies business rules to route claims efficiently
- **Fraud Detection**: Flags suspicious claims using keyword analysis
- **Batch Processing**: Handles multiple documents simultaneously

## 🚀 Quick Start

### 1. Installation
```bash
# Clone repository
git clone https://github.com/yourusername/insurance-claims-agent.git
cd insurance-claims-agent

# Create virtual environment (optional but recommended)
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Setup
```bash
# Create necessary directories
mkdir -p data/sample_documents output
```

### 3. Usage
```bash
# Process single claim
python main.py

# Process batch of claims
python -c "from main import AutonomousClaimsAgent; agent = AutonomousClaimsAgent(); print(agent.process_batch('data/sample_documents/'))"
```

### Project Structure

```text 
insurance-claims-agent/
├── agents/                 # Core agent classes
│   ├── extractor.py       # Data extraction logic
│   └── router.py         # Claim routing logic
├── utils/                 # Utility functions
│   ├── pdf_parser.py     # PDF/text parsing
│   └── field_validator.py # Data validation
├── data/                 # Sample documents
├── tests/                # Unit tests
├── output/               # Processing results
├── main.py              # Main application
├── config.py            # Configuration
└── requirements.txt     # Dependencies
```

### Output Format
```json
{
  "extractedFields": {
    "policy_number": "AUTO2024001",
    "policyholder_name": "John Doe",
    "date_of_loss": "01/15/2024",
    "location_of_loss": "123 Main St",
    "vehicle_year": "2021",
    "vehicle_make": "Honda",
    "vehicle_model": "Accord",
    "vin": "1HGCM82633A123456",
    "estimate_amount": 2500.0,
    "description": "Rear-end collision at stop light"
  },
  "missingFields": [],
  "recommendedRoute": "fast_track",
  "reasoning": "Estimate $2,500.00 below $25,000"
}
```

### Testing
```bash
# Run unit tests
python -m pytest tests/

# Test with sample documents
python create_samples.py  # Creates test documents
python main.py           # Processes them
```
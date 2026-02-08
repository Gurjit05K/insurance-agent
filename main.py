import json
import os
import sys
from datetime import datetime
from config import Config
from agents.extractor import ClaimsExtractor
from agents.router import ClaimsRouter

class AutonomousClaimsAgent:
    """Main autonomous claims processing agent"""
    
    def __init__(self):
        self.config = Config()
        self.extractor = ClaimsExtractor(self.config)
        self.router = ClaimsRouter(self.config)
        self.results = []
    
    def process_claim(self, file_path: str) -> Dict:
        """
        Process a single claim document
        
        Args:
            file_path: Path to the FNOL document
            
        Returns:
            Dictionary with processing results
        """
        print(f"\n{'='*60}")
        print(f"Processing: {os.path.basename(file_path)}")
        print(f"{'='*60}")
        
        # Extract data
        extraction_result = self.extractor.extract_from_pdf(file_path)
        
        # Route claim
        routing_decision = self.router.route_claim(extraction_result)
        
        # Prepare final output
        result = {
            "extractedFields": extraction_result["extracted_fields"],
            "missingFields": extraction_result["missing_fields"],
            "dataIssues": extraction_result.get("data_issues", []),
            "claimType": extraction_result.get("claim_type"),
            "hasAttachments": extraction_result.get("has_attachments", False),
            "recommendedRoute": routing_decision["recommended_route"],
            "reasoning": routing_decision["reasoning"],
            "flags": routing_decision.get("flags", []),
            "priority": routing_decision.get("priority", "normal"),
            "estimatedProcessingTime": routing_decision.get("estimated_processing_time", "N/A"),
            "metadata": {
                "file": os.path.basename(file_path),
                "fileSize": self._get_file_size(file_path),
                "processingTimestamp": datetime.now().isoformat(),
                "extractionTime": "N/A",  # Would track in production
                "agentVersion": "1.0.0"
            }
        }
        
        # Display summary
        self._display_summary(result)
        
        return result
    
    def process_batch(self, directory_path: str) -> Dict:
        """Process all documents in a directory"""
        print(f"\n{'#'*60}")
        print(f"BATCH PROCESSING: {directory_path}")
        print(f"{'#'*60}")
        
        # Find all files in directory
        supported_extensions = ['.pdf', '.txt', '.PDF', '.TXT']
        files = []
        for ext in supported_extensions:
            files.extend([f for f in os.listdir(directory_path) if f.endswith(ext)])
        
        print(f"Found {len(files)} document(s) to process")
        
        results = []
        for file in files:
            file_path = os.path.join(directory_path, file)
            try:
                result = self.process_claim(file_path)
                results.append(result)
            except Exception as e:
                error_result = {
                    "error": str(e),
                    "file": file,
                    "status": "failed"
                }
                results.append(error_result)
                print(f"❌ Error processing {file}: {e}")
        
        # Generate batch summary
        summary = self._generate_batch_summary(results)
        
        return {
            "batchResults": results,
            "summary": summary,
            "timestamp": datetime.now().isoformat()
        }
    
    def _display_summary(self, result: Dict):
        """Display a summary of processing results"""
        print(f"\n📋 EXTRACTION SUMMARY:")
        print(f"  • Fields extracted: {len(result['extractedFields'])}")
        print(f"  • Missing fields: {len(result['missingFields'])}")
        if result['missingFields']:
            print(f"    Missing: {', '.join(result['missingFields'])}")
        
        if result['dataIssues']:
            print(f"  • Data issues: {len(result['dataIssues'])}")
            for issue in result['dataIssues'][:3]:  # Show first 3 issues
                print(f"    - {issue}")
        
        print(f"  • Claim type: {result['claimType']}")
        
        print(f"\n🎯 ROUTING DECISION:")
        print(f"  • Route: {result['recommendedRoute']}")
        print(f"  • Reasoning: {result['reasoning']}")
        print(f"  • Priority: {result['priority']}")
        print(f"  • Est. processing time: {result['estimatedProcessingTime']}")
        
        if result['flags']:
            print(f"  • Flags: {', '.join(result['flags'])}")
    
    def _generate_batch_summary(self, results: List[Dict]) -> Dict:
        """Generate summary statistics for batch processing"""
        successful = [r for r in results if "error" not in r]
        failed = [r for r in results if "error" in r]
        
        # Count routes
        route_counts = {}
        claim_type_counts = {}
        
        for result in successful:
            route = result.get("recommendedRoute", "unknown")
            claim_type = result.get("claimType", "unknown")
            
            route_counts[route] = route_counts.get(route, 0) + 1
            claim_type_counts[claim_type] = claim_type_counts.get(claim_type, 0) + 1
        
        return {
            "totalDocuments": len(results),
            "successfullyProcessed": len(successful),
            "failed": len(failed),
            "successRate": f"{(len(successful)/len(results)*100):.1f}%" if results else "0%",
            "routeDistribution": route_counts,
            "claimTypeDistribution": claim_type_counts,
            "averageFieldsExtracted": self._calculate_average_fields(successful),
            "mostCommonRoute": max(route_counts, key=route_counts.get) if route_counts else "N/A"
        }
    
    def _calculate_average_fields(self, results: List[Dict]) -> float:
        """Calculate average number of fields extracted"""
        if not results:
            return 0.0
        
        total_fields = sum(len(r.get("extractedFields", {})) for r in results)
        return round(total_fields / len(results), 1)
    
    def _get_file_size(self, file_path: str) -> str:
        """Get file size in readable format"""
        try:
            size = os.path.getsize(file_path)
            if size < 1024:
                return f"{size} B"
            elif size < 1024 * 1024:
                return f"{size/1024:.1f} KB"
            else:
                return f"{size/(1024*1024):.1f} MB"
        except:
            return "N/A"
    
    def save_results(self, results: Dict, output_dir: str = "output"):
        """Save results to JSON file"""
        os.makedirs(output_dir, exist_ok=True)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = os.path.join(output_dir, f"claims_results_{timestamp}.json")
        
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, default=str, ensure_ascii=False)
        
        print(f"\n💾 Results saved to: {output_file}")
        return output_file

def main():
    """Main execution function"""
    print("\n" + "="*60)
    print("AUTONOMOUS INSURANCE CLAIMS PROCESSING AGENT")
    print("="*60)
    
    # Initialize agent
    agent = AutonomousClaimsAgent()
    
    # Create sample directory if it doesn't exist
    sample_dir = "data/sample_documents"
    os.makedirs(sample_dir, exist_ok=True)
    
    # Check if we have the provided ACORD form
    acord_pdf = os.path.join(sample_dir, "ACORD-Automobile-Loss-Notice-12.05.16.pdf")
    
    if os.path.exists(acord_pdf):
        print("\n📄 Processing provided ACORD form...")
        result = agent.process_claim(acord_pdf)
        
        # Save individual result
        agent.save_results(result)
        
        # Also save in assignment format
        assignment_output = {
            "extractedFields": result["extractedFields"],
            "missingFields": result["missingFields"],
            "recommendedRoute": result["recommendedRoute"],
            "reasoning": result["reasoning"]
        }
        
        with open("output/assignment_output.json", "w") as f:
            json.dump(assignment_output, f, indent=2)
        print("💾 Assignment output saved to: output/assignment_output.json")
        
    else:
        print(f"\n⚠️  ACORD PDF not found at: {acord_pdf}")
        print("Creating sample documents for testing...")
        
        # Create sample documents
        create_sample_documents(sample_dir)
        
        # Process batch
        batch_result = agent.process_batch(sample_dir)
        
        # Save batch results
        agent.save_results(batch_result)
    
    print("\n✅ Processing complete!")

def create_sample_documents(directory: str):
    """Create sample FNOL documents for testing"""
    samples = {
        "normal_claim.txt": """POLICY NUMBER: AUTO2024001
NAME OF INSURED: JOHN A. DOE
DATE OF LOSS: 01/15/2024
TIME: 2:30 PM
LOCATION OF LOSS: 123 MAIN ST, SPRINGFIELD, IL 62704
V.I.N.: 1HGCM82633A123456
YEAR: 2021
MAKE: HONDA
MODEL: ACCORD
ESTIMATE AMOUNT: $2,500.00
DESCRIPTION OF ACCIDENT: REAR-END COLLISION AT STOP LIGHT. MINOR DAMAGE TO BUMPER.
DRIVER'S NAME: JOHN DOE
CONTACT PHONE: (555) 123-4567""",
        
        "injury_claim.txt": """POLICY NUMBER: INJ2024001
INSURED: SARAH M. WILSON
DATE OF LOSS: 01/10/2024
LOCATION: INTERSECTION OF 5TH AND MAPLE
DESCRIPTION: T-BONE COLLISION WITH SERIOUS INJURIES. DRIVER SUSTAINED BROKEN ARM AND WAS TRANSPORTED TO HOSPITAL VIA AMBULANCE. MEDICAL TREATMENT ONGOING.
ESTIMATE AMOUNT: $45,000
VIN: 5XYZU123456789012""",
        
        "fraud_claim.txt": """POLICY: FRAUD2024001
INSURED NAME: ROBERT JOHNSON
LOSS DATE: 12/28/2023
DESCRIPTION: THE STORY SEEMS INCONSISTENT WITH THE DAMAGE. VEHICLE DAMAGE DOESN'T MATCH THE DESCRIBED ACCIDENT. POSSIBLY STAGED INCIDENT. NO WITNESSES.
ESTIMATE: $18,500
VIN: 2G1WF52E259123456""",
        
        "theft_claim.txt": """POLICY NUMBER: THFT2024001
INSURED: MICHAEL BROWN
DATE OF LOSS: 01/05/2024
LOCATION: PARKING GARAGE, 456 OAK ST
DESCRIPTION: VEHICLE STOLEN FROM PARKING GARAGE OVERNIGHT. POLICE REPORT FILED #2024-00123. VEHICLE WAS LOCKED.
VIN: JM1BL1H45A1234567
YEAR: 2010
MAKE: MAZDA
MODEL: 3"""
    }
    
    for filename, content in samples.items():
        filepath = os.path.join(directory, filename)
        with open(filepath, 'w') as f:
            f.write(content)
        print(f"Created: {filename}")
    
    print(f"\nCreated {len(samples)} sample documents in {directory}")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nProcess interrupted by user.")
        sys.exit(0)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        sys.exit(1)
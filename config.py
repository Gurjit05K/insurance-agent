class Config:
    # Routing thresholds
    FAST_TRACK_THRESHOLD = 25000
    
    # Keywords for fraud detection
    INVESTIGATION_KEYWORDS = ["fraud", "inconsistent", "staged", "false", "fake", "suspect", 
                              "suspicious", "questionable", "doubtful", "unbelievable"]
    
    # Keywords for injury detection
    INJURY_KEYWORDS = ["injury", "injured", "hurt", "pain", "hospital", "ambulance", 
                       "medical", "treatment", "doctor", "emergency", "whiplash", "fracture"]
    
    # Required fields (must be present for auto-processing)
    REQUIRED_FIELDS = [
        "policy_number",
        "policyholder_name",
        "date_of_loss",
        "location_of_loss",
        "description",
        "vehicle_year",
        "vehicle_make",
        "vehicle_model",
        "vin"
    ]
    
    # Optional fields (nice to have)
    OPTIONAL_FIELDS = [
        "time_of_loss",
        "estimate_amount",
        "plate_number",
        "driver_name",
        "contact_name",
        "contact_phone",
        "child_seat_installed",
        "child_seat_in_use",
        "child_seat_damaged"
    ]
from typing import Dict, Any, List

class ValidationError(Exception):
    """Exception raised for validation errors with structured field data."""
    def __init__(self, message: str, field_errors: Dict[str, List[str]] = None):
        super().__init__(message)
        self.field_errors = field_errors or {}

def add_error(errors: Dict[str, List[str]], field: str, message: str):
    """Helper to add an error message to a specific field."""
    if field not in errors:
        errors[field] = []
    errors[field].append(message)

def build_error_response(message: str, field_errors: Dict[str, List[str]]) -> Dict[str, Any]:
    """Builds a standardized error response dictionary."""
    return {
        "error": message,
        "details": field_errors
    }

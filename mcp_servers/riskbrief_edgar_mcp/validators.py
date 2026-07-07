import re

def validate_email(email: str) -> bool:
    if not email:
        return False
    # Simple regex for email validation
    return bool(re.match(r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$", email))

def validate_ticker(ticker: str) -> bool:
    if not ticker:
        return False
    # US stocks and ETFs typically have 1-5 alphabetical characters
    # Optionally support suffixes like -A or .A
    return bool(re.match(r"^[A-Za-z]{1,5}([.-][A-Za-z])?$", ticker))

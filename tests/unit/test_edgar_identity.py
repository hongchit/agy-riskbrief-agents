import edgar
from mcp_servers.riskbrief_edgar_mcp.edgar_client import resolve_security

def test_resolve_security_sets_identity():
    """Verify that calling resolve_security with user email and organization sets the SEC User-Agent identity correctly in the edgar library."""
    test_email = "new_test_analyst@example.com"
    test_org = "TestOrg"

    # Call resolve_security with our specific email and organization
    res = resolve_security("NVDA", user_email=test_email, organization=test_org)

    # Resolve security should successfully set the global identity in the edgar client
    current_identity = edgar.get_identity()
    
    assert test_email in current_identity, f"Expected '{test_email}' to be in EDGAR identity, got: {current_identity}"
    assert test_org in current_identity, f"Expected '{test_org}' to be in EDGAR identity, got: {current_identity}"

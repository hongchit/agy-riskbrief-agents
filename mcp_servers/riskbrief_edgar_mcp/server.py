from fastmcp import FastMCP
from mcp_servers.riskbrief_edgar_mcp import tools

mcp = FastMCP("riskbrief-edgar-mcp")

# Register the read-only tools
mcp.tool()(tools.resolve_security)
mcp.tool()(tools.get_latest_filing_metadata)
mcp.tool()(tools.get_filing_section)
mcp.tool()(tools.get_latest_8k_summary)
mcp.tool()(tools.get_consecutive_annual_reports)
mcp.tool()(tools.estimate_text_tokens)

if __name__ == "__main__":
    mcp.run()

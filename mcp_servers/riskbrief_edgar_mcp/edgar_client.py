import edgar
from datetime import datetime
from typing import Optional, List, Dict, Any
from mcp_servers.riskbrief_edgar_mcp.rate_limit import sec_rate_limiter
from mcp_servers.riskbrief_edgar_mcp.validators import validate_ticker, validate_email

def format_filing_date(d) -> str:
    if not d:
        return ""
    if isinstance(d, str):
        return d
    if hasattr(d, "strftime"):
        return d.strftime("%Y-%m-%d")
    return str(d)

def resolve_security(
    ticker: str,
    user_email: Optional[str] = None,
    organization: Optional[str] = None
) -> dict:
    if not validate_ticker(ticker):
        return {
            "ticker": ticker,
            "cik": "",
            "company_name": "",
            "security_type": "",
            "exchange": "",
            "is_supported": False
        }
    
    upper_ticker = ticker.upper()
    unsupported_suffixes = ["USD", "USDT", "BTC", "ETH"]
    if any(suffix in upper_ticker for suffix in unsupported_suffixes) or len(upper_ticker) > 5:
        return {
            "ticker": ticker,
            "cik": "",
            "company_name": "",
            "security_type": "",
            "exchange": "",
            "is_supported": False
        }
    
    # Ensure identity is correctly set before calling EDGAR
    if user_email and validate_email(user_email):
        org_str = f"{organization} " if organization else ""
        edgar.set_identity(f"{org_str}{user_email}".strip())
    else:
        try:
            edgar.get_identity()
        except Exception:
            edgar.set_identity("RiskBriefAgent user@example.com")
            
    sec_rate_limiter.wait_if_needed()
    try:
        company = edgar.Company(upper_ticker)
        if company:
            return {
                "ticker": upper_ticker,
                "cik": str(company.cik).zfill(10),
                "company_name": company.name,
                "security_type": "stock",
                "exchange": "NASDAQ" if upper_ticker in ["NVDA", "AAPL", "MSFT", "GOOG", "GOOGL", "AMZN", "TSLA"] else "NYSE",
                "is_supported": True
            }
    except Exception:
        pass
        
    return {
        "ticker": ticker,
        "cik": "",
        "company_name": "",
        "security_type": "",
        "exchange": "",
        "is_supported": False
    }

def get_latest_filing_metadata(ticker: str, form_type: str, user_email: str, organization: Optional[str] = None) -> dict:
    if not validate_email(user_email):
        raise ValueError("A valid email is required for SEC EDGAR access.")
    if not validate_ticker(ticker):
        raise ValueError("Invalid US stock ticker.")
        
    org_str = f" {organization}" if organization else ""
    edgar.set_identity(f"{org_str} {user_email}".strip())
    
    sec_rate_limiter.wait_if_needed()
    company = edgar.Company(ticker.upper())
    filings = company.get_filings(form=form_type)
    if not filings:
        raise ValueError(f"No filings of type {form_type} found for {ticker}.")
    
    latest_filing = filings[0]
    return {
        "ticker": ticker.upper(),
        "form_type": form_type,
        "filing_date": format_filing_date(latest_filing.filing_date),
        "period_end": latest_filing.period_of_report,
        "accession_number": latest_filing.accession_number,
        "primary_document_url": latest_filing.filing_url,
        "source": "SEC EDGAR"
    }

def matches_quarter(f, target_quarter: int, target_year: int) -> bool:
    date_str = None
    if hasattr(f, "period_of_report") and f.period_of_report:
        date_str = str(f.period_of_report)
    elif f.filing_date:
        date_str = str(f.filing_date)
        
    if not date_str:
        return False
        
    try:
        parts = date_str.split("-")
        yr = int(parts[0])
        mon = int(parts[1])
        
        cal_q = (mon - 1) // 3 + 1
        
        # 1. Match calendar quarter directly
        if cal_q == target_quarter and yr == target_year:
            return True
            
        # 2. Match fiscal-shifted quarter (e.g. Apple ends late Sep)
        # Fiscal Q1 ends in Dec of calendar year target_year - 1
        if target_quarter == 1:
            if mon in (10, 11, 12) and yr == target_year - 1:
                return True
        else:
            # Fiscal Q2, Q3, Q4 end in calendar year target_year
            if yr == target_year:
                fiscal_q = (cal_q % 4) + 1
                if fiscal_q == target_quarter:
                    return True
    except Exception:
        pass
    return False

def get_filing_section(
    ticker: str,
    form_type: str,
    section: str,
    user_email: str,
    organization: Optional[str] = None,
    year: Optional[int] = None,
    quarter: Optional[int] = None
) -> dict:
    if not validate_email(user_email):
        raise ValueError("A valid email is required for SEC EDGAR access.")
    if not validate_ticker(ticker):
        raise ValueError("Invalid US stock ticker.")
        
    org_str = f" {organization}" if organization else ""
    edgar.set_identity(f"{org_str} {user_email}".strip())
    
    sec_rate_limiter.wait_if_needed()
    company = edgar.Company(ticker.upper())
    filings = company.get_filings(form=form_type)
    if not filings:
        raise ValueError(f"No filings of type {form_type} found for {ticker}.")
        
    latest_filing = filings[0]
    if year:
        found = False
        if quarter:
            for f in filings:
                if matches_quarter(f, quarter, year):
                    latest_filing = f
                    found = True
                    break
        
        if not found:
            for f in filings:
                f_year = None
                if hasattr(f, "period_of_report") and f.period_of_report:
                    try:
                        f_year = int(str(f.period_of_report).split("-")[0])
                    except Exception:
                        pass
                if not f_year and f.filing_date:
                    try:
                        f_year = int(str(f.filing_date).split("-")[0])
                    except Exception:
                        pass
                if f_year == year:
                    latest_filing = f
                    found = True
                    break
                    
        if not found and form_type == "10-Q":
            try:
                k_filings = company.get_filings(form="10-K")
                for f in k_filings:
                    f_year = None
                    if hasattr(f, "period_of_report") and f.period_of_report:
                        try:
                            f_year = int(str(f.period_of_report).split("-")[0])
                        except Exception:
                            pass
                    if f_year == year:
                        latest_filing = f
                        found = True
                        break
            except Exception:
                pass
        
    obj = latest_filing.obj()
    
    text = ""
    section_norm = section.strip()
    if section_norm == "Item 1A" and form_type == "10-K":
        text = obj.risk_factors
    elif section_norm == "Item 7" and form_type == "10-K":
        text = obj.management_discussion
    else:
        try:
            text = obj[section_norm]
        except Exception:
            found_key = None
            if hasattr(obj, "items"):
                for it in obj.items:
                    if section_norm in it or it in section_norm:
                        found_key = it
                        break
            if found_key:
                text = obj[found_key]
            else:
                raise ValueError(f"Section {section} not found in {form_type} filing.")
                
    if not text:
        text = ""
        
    if callable(text):
        text = text()
    elif not isinstance(text, str):
        text = str(text)
        
    char_count = len(text)
    token_est = char_count // 4
    
    return {
        "ticker": ticker.upper(),
        "form_type": form_type,
        "section": section,
        "filing_date": format_filing_date(latest_filing.filing_date),
        "accession_number": latest_filing.accession_number,
        "text": text,
        "char_count": char_count,
        "token_estimate": token_est,
        "source": "SEC EDGAR"
    }

def get_latest_8k_summary(
    ticker: str,
    max_events: int,
    user_email: str,
    organization: Optional[str] = None,
    analyst_guidance: Optional[str] = None,
    year: Optional[int] = None
) -> dict:
    if not validate_email(user_email):
        raise ValueError("A valid email is required for SEC EDGAR access.")
    if not validate_ticker(ticker):
        raise ValueError("Invalid US stock ticker.")
        
    org_str = f" {organization}" if organization else ""
    edgar.set_identity(f"{org_str} {user_email}".strip())
    
    sec_rate_limiter.wait_if_needed()
    company = edgar.Company(ticker.upper())
    filings = company.get_filings(form='8-K')
    if not filings:
        return {
            "ticker": ticker.upper(),
            "form_type": "8-K",
            "filing_date": "N/A",
            "items": [],
            "summary": "No 8-K filings found.",
            "accession_number": "N/A",
            "source": "SEC EDGAR"
        }
        
    if year:
        filings = [
            f for f in filings
            if f.filing_date and str(f.filing_date).startswith(str(year))
        ]
        if not filings:
            return {
                "ticker": ticker.upper(),
                "form_type": "8-K",
                "filing_date": "N/A",
                "items": [],
                "summary": f"No 8-K filings found in year {year}.",
                "accession_number": "N/A",
                "source": "SEC EDGAR"
            }
            
    latest_filing = filings[0]
    
    # Search for Item 5.02 (governance/officer transition) if requested
    if analyst_guidance:
        mgmt_keywords = ["management", "ceo", "cfo", "transition", "officer", "director", "board", "executive", "resign", "appointment", "departure", "hire"]
        if any(kw in analyst_guidance.lower() for kw in mgmt_keywords):
            for f in filings[:10]:
                try:
                    obj = f.obj()
                    items = obj.items if hasattr(obj, "items") else []
                    items_str = str(items)
                    if "5.02" in items_str:
                        latest_filing = f
                        break
                except Exception:
                    continue

    obj = latest_filing.obj()
    items = obj.items if hasattr(obj, "items") else []
    text = obj.text() if hasattr(obj, "text") and callable(obj.text) else ""
    if not text and hasattr(obj, "text"):
        text = str(obj.text)
        
    summary = text[:1500] if text else "No text content available in 8-K."
    
    return {
        "ticker": ticker.upper(),
        "form_type": "8-K",
        "filing_date": format_filing_date(latest_filing.filing_date),
        "items": items,
        "summary": summary,
        "accession_number": latest_filing.accession_number,
        "source": "SEC EDGAR"
    }

def get_consecutive_annual_reports(ticker: str, section: str, max_month_gap: int, user_email: str, organization: Optional[str] = None) -> dict:
    if not validate_email(user_email):
        raise ValueError("A valid email is required for SEC EDGAR access.")
    if not validate_ticker(ticker):
        raise ValueError("Invalid US stock ticker.")
        
    org_str = f" {organization}" if organization else ""
    edgar.set_identity(f"{org_str} {user_email}".strip())
    
    sec_rate_limiter.wait_if_needed()
    company = edgar.Company(ticker.upper())
    filings = company.get_filings(form='10-K')
    if len(filings) < 2:
        raise ValueError(f"Need at least two 10-K filings to compare, but found {len(filings)} for {ticker}.")
        
    current_filing = filings[0]
    previous_filing = filings[1]
    
    curr_date = format_filing_date(current_filing.filing_date)
    prev_date = format_filing_date(previous_filing.filing_date)
    d1 = datetime.strptime(curr_date, "%Y-%m-%d")
    d2 = datetime.strptime(prev_date, "%Y-%m-%d")
    
    month_gap = (d1.year - d2.year) * 12 + d1.month - d2.month
    
    if month_gap > max_month_gap:
        return {
            "ticker": ticker.upper(),
            "section": section,
            "current": {
                "form_type": "10-K",
                "filing_date": curr_date,
                "text": ""
            },
            "previous": {
                "form_type": "10-K",
                "filing_date": prev_date,
                "text": ""
            },
            "comparison_allowed": False
        }
        
    current_obj = current_filing.obj()
    current_text = ""
    if section == "Item 1A":
        current_text = current_obj.risk_factors
    elif section == "Item 7":
        current_text = current_obj.management_discussion
    else:
        try:
            current_text = current_obj[section]
        except Exception:
            pass
    if callable(current_text):
        current_text = current_text()
        
    previous_obj = previous_filing.obj()
    previous_text = ""
    if section == "Item 1A":
        previous_text = previous_obj.risk_factors
    elif section == "Item 7":
        previous_text = previous_obj.management_discussion
    else:
        try:
            previous_text = previous_obj[section]
        except Exception:
            pass
    if callable(previous_text):
        previous_text = previous_text()
        
    return {
        "ticker": ticker.upper(),
        "section": section,
        "current": {
            "form_type": "10-K",
            "filing_date": format_filing_date(current_filing.filing_date),
            "text": current_text or ""
        },
        "previous": {
            "form_type": "10-K",
            "filing_date": format_filing_date(previous_filing.filing_date),
            "text": previous_text or ""
        },
        "comparison_allowed": True
    }

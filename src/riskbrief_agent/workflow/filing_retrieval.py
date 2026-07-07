from mcp_servers.riskbrief_edgar_mcp import edgar_client
from src.riskbrief_agent.nlp_preprocessor import preprocess_text
from src.riskbrief_agent.schemas.retrieval_plan import RetrievalPlan
from src.riskbrief_agent.schemas.filing_evidence import FilingEvidenceBundle, SectionEvidence

def execute_retrieval(plan: RetrievalPlan, email: str, organization: str = None) -> FilingEvidenceBundle:
    """Retrieve all SEC filing sections outlined in the RetrievalPlan.

    Enforces email validation, security resolution, and applies local NLP preprocessing.

    Args:
        plan: The generated retrieval plan.
        email: The user's compliance email.
        organization: Optional organization details.

    Returns:
        A FilingEvidenceBundle populated with retrieved and preprocessed sections.
    """
    # 1. Resolve security
    sec_info = edgar_client.resolve_security(plan.ticker, user_email=email, organization=organization)
    if not sec_info.get("is_supported"):
        raise ValueError(
            f"Filing retrieval blocked: Ticker '{plan.ticker}' is not supported or not found on SEC EDGAR. "
            "Only US stocks and ETFs are supported."
        )

    company_name = sec_info.get("company_name")
    primary_sections = []
    optional_sections = []

    # 2. Retrieve primary sections (Item 1A)
    for sec_name in plan.sections:
        data = edgar_client.get_filing_section(
            ticker=plan.ticker,
            form_type="10-K",
            section=sec_name,
            user_email=email,
            organization=organization
        )
        raw_text = data.get("text", "")
        proc_text, applied, msg = preprocess_text(raw_text)

        sec_ev = SectionEvidence(
            ticker=plan.ticker,
            form_type="10-K",
            section=sec_name,
            filing_date=str(data.get("filing_date", "")),
            accession_number=data.get("accession_number", ""),
            text=proc_text,
            char_count=len(proc_text),
            token_estimate=len(proc_text) // 4,
            source="SEC EDGAR",
            preprocessed=applied,
            preprocessing_message=msg if applied else None
        )
        primary_sections.append(sec_ev)

    # 3. Retrieve optional sections (Item 7, Item 7A)
    for sec_name in plan.optional_sections:
        try:
            data = edgar_client.get_filing_section(
                ticker=plan.ticker,
                form_type="10-K",
                section=sec_name,
                user_email=email,
                organization=organization
            )
            raw_text = data.get("text", "")
            proc_text, applied, msg = preprocess_text(raw_text)

            sec_ev = SectionEvidence(
                ticker=plan.ticker,
                form_type="10-K",
                section=sec_name,
                filing_date=str(data.get("filing_date", "")),
                accession_number=data.get("accession_number", ""),
                text=proc_text,
                char_count=len(proc_text),
                token_estimate=len(proc_text) // 4,
                source="SEC EDGAR",
                preprocessed=applied,
                preprocessing_message=msg if applied else None
            )
            optional_sections.append(sec_ev)
        except Exception:
            # Log/pass if optional sections are missing in filing
            pass

    # 4. Retrieve latest 10-Q Item 1A
    latest_10q_section = None
    if plan.include_10q:
        try:
            data = edgar_client.get_filing_section(
                ticker=plan.ticker,
                form_type="10-Q",
                section="Item 1A",
                user_email=email,
                organization=organization
            )
            raw_text = data.get("text", "")
            proc_text, applied, msg = preprocess_text(raw_text)

            latest_10q_section = SectionEvidence(
                ticker=plan.ticker,
                form_type="10-Q",
                section="Item 1A",
                filing_date=str(data.get("filing_date", "")),
                accession_number=data.get("accession_number", ""),
                text=proc_text,
                char_count=len(proc_text),
                token_estimate=len(proc_text) // 4,
                source="SEC EDGAR",
                preprocessed=applied,
                preprocessing_message=msg if applied else None
            )
        except Exception:
            pass

    # 5. Retrieve latest 8-K
    latest_8k_summary = None
    if plan.include_8k:
        try:
            data = edgar_client.get_latest_8k_summary(
                ticker=plan.ticker,
                max_events=1,
                user_email=email,
                organization=organization
            )
            latest_8k_summary = data
        except Exception:
            pass

    # 6. Retrieve comparison consecutive 10-K
    comparison_previous_10k = None
    if plan.compare_previous_10k:
        try:
            data = edgar_client.get_consecutive_annual_reports(
                ticker=plan.ticker,
                section="Item 1A",
                max_month_gap=13,
                user_email=email,
                organization=organization
            )
            if data.get("comparison_allowed"):
                cur_text = data["current"].get("text", "")
                prev_text = data["previous"].get("text", "")
                proc_cur, c_applied, c_msg = preprocess_text(cur_text)
                proc_prev, p_applied, p_msg = preprocess_text(prev_text)

                data["current"]["text"] = proc_cur
                data["previous"]["text"] = proc_prev
            
            comparison_previous_10k = data
        except Exception:
            pass

    return FilingEvidenceBundle(
        ticker=plan.ticker,
        company_name=company_name,
        primary_sections=primary_sections,
        optional_sections=optional_sections,
        latest_10q_section=latest_10q_section,
        latest_8k_summary=latest_8k_summary,
        comparison_previous_10k=comparison_previous_10k
    )

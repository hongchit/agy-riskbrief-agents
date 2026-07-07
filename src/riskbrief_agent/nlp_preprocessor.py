import re
from typing import Tuple, List

def preprocess_text(text: str, token_threshold: int = 15000) -> Tuple[str, bool, str]:
    """Preprocess and optionally compress a large filing section to fit token constraints.

    Args:
        text: Raw SEC filing section text.
        token_threshold: Token count threshold above which compression is triggered.

    Returns:
        A tuple of (processed_text, applied, status_message)
    """
    if not text:
        return "", False, "No text provided."

    # Estimate tokens using 4-character rule of thumb
    token_est = len(text) // 4
    if token_est <= token_threshold:
        return text, False, "No preprocessing/compression applied (within token limit)."

    # Splitting into paragraphs
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    if len(paragraphs) < 3:
        paragraphs = [p.strip() for p in text.split("\n") if p.strip()]

    compressed_paragraphs = []
    headings_count = 0
    boilerplate_removed_count = 0

    # Boilerplate patterns to drop
    boilerplate_patterns = [
        r"consequence of these or other factors",
        r"please refer to the description of risks",
        r"forward-looking statements",
        r"not present in this report",
        r"described elsewhere in this",
    ]

    for p in paragraphs:
        # Check for boilerplate
        is_boilerplate = False
        for pattern in boilerplate_patterns:
            if re.search(pattern, p, re.IGNORECASE):
                is_boilerplate = True
                boilerplate_removed_count += 1
                break
        
        if is_boilerplate:
            continue

        # Detect heading vs description paragraph
        # Heuristics for headings:
        # 1. Very short (less than 200 characters) and doesn't end with standard punctuation (. ? !)
        # 2. Or matches common bullet/numbered item formats (e.g. "Item 1A.", "•", "1.")
        # 3. Or capitalized
        if (len(p) < 200 and not p.endswith(".") and not p.endswith("!") and not p.endswith("?")) or (len(p) < 120):
            compressed_paragraphs.append(f"\n### Heading: {p}")
            headings_count += 1
        else:
            # Extract first 2 sentences as a summary
            sentences = re.split(r'(?<=[.!?])\s+', p)
            summary_sentences = sentences[:2]
            summary_text = " ".join(summary_sentences)
            
            # If the paragraph is very long, add a placeholder
            if len(sentences) > 2:
                summary_text += " [Summary of details...]"
                
            compressed_paragraphs.append(summary_text)

    compressed_text = "\n".join(compressed_paragraphs)
    new_token_est = len(compressed_text) // 4

    message = (
        f"NLP preprocessing applied: compressed raw text from ~{token_est} tokens to "
        f"~{new_token_est} tokens, extracting {headings_count} headings and removing {boilerplate_removed_count} boilerplate sections."
    )

    return compressed_text, True, message

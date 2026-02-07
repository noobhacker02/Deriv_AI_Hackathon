"""
Configuration for DFSA COB Selective Rule Extractor
Defines safe zones and system parameters
"""

# PDF Safe Zones - Only self-contained sections
SAFE_ZONES = [
    {"section": "Marketing Core", "pages": (23, 28), "module": "COB 3.2-3.3"},
    {"section": "Promotions", "pages": (77, 81), "module": "COB 6.12"},
    {"section": "Risk Warnings", "pages": (85, 86), "module": "COB 6.16"},
    {"section": "Perf Reporting", "pages": (211, 215), "module": "Appendix 2"},
    {"section": "Crypto Assets", "pages": (155, 157), "module": "COB 15.3"},
    {"section": "Stored Value", "pages": (239, 240), "module": "Appendix 7"}
]

# System Parameters
PDF_PATH = "DFSA_COB.pdf"  # Input PDF file name
OUTPUT_DIR = "output"
DRAFT_RULES_FILE = "draft_rules.json"
ACTIVE_RULES_FILE = "active_rules.json"
LOG_FILE = "extraction.log"

# LLM Configuration
# Primary: Gemini Flash 1.5 (2 keys for load balancing)
# Fallback: Mistral Small via OpenRouter
LLM_TEMPERATURE = 0.1  # Low temperature for consistent output
LLM_MAX_TOKENS = 2000

# Vision Model Configuration
# Mistral Pixtral for ad image text extraction
VISION_MODEL = "pixtral-12b-2409"
VISION_TEMPERATURE = 0.1
VISION_MAX_TOKENS = 1000

# Processing Options
SKIP_GUIDANCE_BLOCKS = True  # Ignore "Guidance" sections
CASE_SENSITIVE_KEYWORDS = False
VERSION_TRACKING = True

# Source Document Metadata
DOCUMENT_VERSION = "COB Module v2023.1"  # Update this when PDF changes
EXTRACTION_DATE = None  # Will be set automatically

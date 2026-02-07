"""
Module 3: The Intelligence Layer
Uses Gemini Flash (gemini-flash-latest) + Mistral Small 3.1 24B (FREE)
"""

import json
import logging
import os
import random
from typing import Optional, Dict, List
from module_chunker import Clause

logger = logging.getLogger(__name__)


# System prompt for rule extraction
SYSTEM_PROMPT = """You are a compliance engineer converting DFSA legal text into structured rules.

TASK: Extract actionable compliance rules. Only extract rules with:
- Prohibitions ("must not", "shall not", "prohibited")
- Mandatory disclosures ("must include", "shall contain")
- Specific requirements

IGNORE: Administrative, procedural, or vague rules.

OUTPUT: Return ONLY valid JSON, no commentary:

{
  "rule_id": "COB 3.2.1",
  "category": "Strict",
  "detection_type": "PROHIBITED_TERM or MISSING_DISCLOSURE or CONDITIONAL_REQUIREMENT",
  "trigger_keywords": ["list", "of", "trigger", "words"],
  "required_strings": ["exact phrases that MUST appear"],
  "prohibited_strings": ["exact phrases that MUST NOT appear"],
  "signal_logic": "One sentence describing the rule",
  "extractable": true
}

EXAMPLES:

INPUT: COB 6.12.3 - A Financial Promotion must not contain any guarantee of future performance.
OUTPUT:
{
  "rule_id": "COB 6.12.3",
  "category": "Strict",
  "detection_type": "PROHIBITED_TERM",
  "trigger_keywords": ["investment", "returns", "profit"],
  "required_strings": [],
  "prohibited_strings": ["guaranteed", "guarantee", "guaranteed returns"],
  "signal_logic": "Flag any guarantee of investment outcomes",
  "extractable": true
}

Now process this clause:"""


class LLMExtractor:
    """Extracts rules using Gemini Flash (2 keys) + Mistral Small 3.1 24B fallback"""
    
    def __init__(self):
        # Get API keys
        self.gemini_key_1 = os.getenv('GEMINI_API_KEY_1')
        self.gemini_key_2 = os.getenv('GEMINI_API_KEY_2')
        self.openrouter_key = os.getenv('OPENROUTER_API_KEY')
        
        # Check availability
        self.gemini_available = bool(self.gemini_key_1 or self.gemini_key_2)
        self.mistral_available = bool(self.openrouter_key)
        
        if not (self.gemini_available or self.mistral_available):
            logger.warning("No API keys found")
            self.api_available = False
        else:
            self.api_available = True
            self._init_clients()
    
    def _init_clients(self):
        """Initialize Gemini and OpenRouter clients"""
        # Gemini
        if self.gemini_available:
            try:
                import google.generativeai as genai
                logger.info("✓ Gemini client initialized")
            except ImportError:
                logger.warning("google-generativeai not installed")
                self.gemini_available = False
        
        # OpenRouter (Mistral)
        if self.mistral_available:
            try:
                import openai
                self.openrouter_client = openai.OpenAI(
                    base_url="https://openrouter.ai/api/v1",
                    api_key=self.openrouter_key
                )
                logger.info("✓ OpenRouter (Mistral) initialized")
            except ImportError:
                logger.warning("openai package not installed")
                self.mistral_available = False
    
    def _call_gemini(self, clause_text: str, key_num: int = 1) -> Optional[str]:
        """Call Gemini Flash (gemini-flash-latest)"""
        try:
            import google.generativeai as genai
            
            # Select key
            key = self.gemini_key_1 if key_num == 1 else self.gemini_key_2
            if not key:
                return None
            
            genai.configure(api_key=key)
            model = genai.GenerativeModel('gemini-flash-latest')  # Latest stable Gemini Flash model
            
            full_prompt = f"{SYSTEM_PROMPT}\n\n{clause_text}"
            
            response = model.generate_content(
                full_prompt,
                generation_config=genai.GenerationConfig(
                    temperature=0.1,
                    max_output_tokens=1500,
                )
            )
            
            return response.text.strip()
            
        except Exception as e:
            logger.error(f"Gemini key {key_num} failed: {e}")
            return None
    
    def _call_mistral_small(self, clause_text: str) -> Optional[str]:
        """Call Mistral Small 3.1 24B via OpenRouter (FREE model)"""
        try:
            response = self.openrouter_client.chat.completions.create(
                model="mistralai/mistral-small-3.1-24b-instruct:free",  # Updated model
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": clause_text}
                ],
                temperature=0.1,
                max_tokens=1500,
                # OpenRouter specific headers
                extra_headers={
                    "HTTP-Referer": "http://localhost:5000",
                    "X-Title": "DFSA Compliance Checker"
                }
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Mistral Small failed: {e}")
            return None
    
    def _call_llm(self, clause_text: str) -> Optional[str]:
        """
        Try APIs in order: Gemini 1 → Gemini 2 → Mistral Small 3.1 24B
        """
        if not self.api_available:
            return None
        
        # Try Gemini (randomize key order for load balancing)
        if self.gemini_available:
            keys = []
            if self.gemini_key_1:
                keys.append(1)
            if self.gemini_key_2:
                keys.append(2)
            
            random.shuffle(keys)
            
            for key_num in keys:
                logger.info(f"Trying Gemini key {key_num}...")
                response = self._call_gemini(clause_text, key_num)
                if response:
                    logger.info(f"✓ Success with Gemini key {key_num}")
                    return response
        
        # Fallback to Mistral Small 3.1 24B
        if self.mistral_available:
            logger.info("Trying Mistral Small 3.1 24B...")
            response = self._call_mistral_small(clause_text)
            if response:
                logger.info("✓ Success with Mistral Small 3.1 24B")
                return response
        
        logger.error("All APIs failed")
        return None
    
    def _parse_response(self, response: str) -> Optional[Dict]:
        """Parse and validate JSON response"""
        if not response:
            return None
        
        # Clean response
        response = response.strip()
        if response.startswith('```'):
            lines = response.split('\n')
            response = '\n'.join(lines[1:-1])
            if response.startswith('json'):
                response = response[4:].strip()
        
        try:
            data = json.loads(response)
            
            # Validate required fields
            required = ['rule_id', 'category', 'detection_type', 'extractable']
            for field in required:
                if field not in data:
                    logger.error(f"Missing field: {field}")
                    return None
            
            # Ensure lists
            for field in ['trigger_keywords', 'required_strings', 'prohibited_strings']:
                if field not in data:
                    data[field] = []
                elif not isinstance(data[field], list):
                    data[field] = [data[field]]
            
            return data
            
        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON: {e}")
            return None
    
    def extract_rule(self, clause: Clause) -> Optional[Dict]:
        """Extract structured rule from clause"""
        logger.info(f"Processing {clause.rule_id}...")
        
        clause_input = f"{clause.rule_id}\n{clause.text}"
        
        response = self._call_llm(clause_input)
        if not response:
            return None
        
        rule = self._parse_response(response)
        if not rule:
            return None
        
        rule['source_text'] = clause.text[:500]
        
        logger.info(f"✓ Extracted: {rule['rule_id']} ({rule['detection_type']})")
        return rule
    
    def extract_batch(self, clauses: List[Clause], max_failures: int = 5) -> List[Dict]:
        """Extract rules from multiple clauses"""
        rules = []
        consecutive_failures = 0
        
        for i, clause in enumerate(clauses):
            logger.info(f"Processing {i+1}/{len(clauses)}: {clause.rule_id}")
            
            rule = self.extract_rule(clause)
            
            if rule and rule.get('extractable'):
                rules.append(rule)
                logger.info(f"  ✓ Added (Total: {len(rules)})")
                consecutive_failures = 0
            else:
                consecutive_failures += 1
                logger.warning(f"  ✗ Failed (Failures: {consecutive_failures})")
                
                if consecutive_failures >= max_failures:
                    logger.error(f"Stopping: {max_failures} failures")
                    break
        
        logger.info(f"Extracted {len(rules)} rules")
        return rules


class MockExtractor:
    """Mock extractor for testing"""
    
    def extract_rule(self, clause: Clause) -> Optional[Dict]:
        text_lower = clause.text.lower()
        
        if 'must not' in text_lower or 'prohibited' in text_lower:
            detection_type = "PROHIBITED_TERM"
            category = "Strict"
        elif 'must include' in text_lower:
            detection_type = "MISSING_DISCLOSURE"
            category = "Strict"
        else:
            detection_type = "CONDITIONAL_REQUIREMENT"
            category = "Ambiguous"
        
        return {
            "rule_id": clause.rule_id,
            "category": category,
            "detection_type": detection_type,
            "trigger_keywords": ["test"],
            "required_strings": [],
            "prohibited_strings": [],
            "signal_logic": f"Mock rule from {clause.rule_id}",
            "extractable": detection_type != "CONDITIONAL_REQUIREMENT",
            "source_text": clause.text[:200]
        }
    
    def extract_batch(self, clauses: List[Clause], **kwargs) -> List[Dict]:
        return [self.extract_rule(c) for c in clauses if self.extract_rule(c)['extractable']]


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    from module_chunker import Clause
    
    test_clause = Clause(
        rule_id="COB 3.2.1",
        text="An Authorised Firm must not make false claims."
    )
    
    extractor = MockExtractor()
    rule = extractor.extract_rule(test_clause)
    
    print("\nMock Test:")
    print(json.dumps(rule, indent=2))
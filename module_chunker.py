"""
Module 2: The Chunker
Breaks raw text into individual clause blocks using regex
Handles nested rules
"""

import re
import logging
from typing import List

logger = logging.getLogger(__name__)


class Clause:
    """Represents a single legal clause"""
    
    def __init__(self, rule_id: str, text: str):
        self.rule_id = rule_id
        self.text = text.strip()
    
    def __repr__(self):
        return f"Clause({self.rule_id})"


class ClauseChunker:
    """Chunks raw text into individual clauses"""
    
    # Regex patterns for rule IDs
    PATTERNS = [
        # COB format: COB 3.2.1, COB 3.2.1(a), COB 3.2.1(a)(i)
        r'^(COB\s+\d+\.\d+\.\d+(?:\([a-z]+\))?(?:\([ivxlc]+\))?)',
        # Appendix format: A2.1.1, A2.1.1(a)
        r'^(A\d+\.\d+\.\d+(?:\([a-z]+\))?)',
        # GEN, GLO formats
        r'^(GEN\s+\d+\.\d+\.\d+)',
        r'^(GLO\s+\d+\.\d+\.\d+)',
    ]
    
    def __init__(self):
        self.compiled_patterns = [re.compile(p, re.MULTILINE | re.IGNORECASE) for p in self.PATTERNS]
    
    def chunk_text(self, text: str) -> List[Clause]:
        """
        Break text into individual clauses
        
        Args:
            text: Raw text from PDF
        
        Returns:
            List of Clause objects
        """
        lines = text.split('\n')
        positions = []
        
        # Find all clause positions
        for line_num, line in enumerate(lines):
            for pattern in self.compiled_patterns:
                match = pattern.match(line.strip())
                if match:
                    rule_id = match.group(1).strip()
                    positions.append({
                        'line_num': line_num,
                        'rule_id': rule_id
                    })
                    break
        
        if not positions:
            logger.warning("No clauses found in text")
            return []
        
        logger.info(f"Found {len(positions)} clauses")
        
        # Extract clause text
        clauses = []
        for i, pos in enumerate(positions):
            start_line = pos['line_num']
            end_line = positions[i + 1]['line_num'] if i + 1 < len(positions) else len(lines)
            
            clause_lines = lines[start_line:end_line]
            clause_text = '\n'.join(clause_lines)
            
            # Skip guidance sections
            if 'guidance' in clause_text.lower()[:100]:
                logger.debug(f"Skipping guidance: {pos['rule_id']}")
                continue
            
            # Skip very short clauses (likely headers)
            if len(clause_text.strip()) < 50:
                continue
            
            clauses.append(Clause(
                rule_id=pos['rule_id'],
                text=clause_text
            ))
        
        logger.info(f"Extracted {len(clauses)} valid clauses")
        return clauses


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    test_text = """
COB 3.2.1
An Authorised Firm must ensure that all Financial Promotions are clear, fair and not misleading.

COB 3.2.2
The Authorised Firm must include regulatory disclosures.

A2.1.1
Performance reporting requirements.
    """
    
    chunker = ClauseChunker()
    clauses = chunker.chunk_text(test_text)
    
    print(f"\nExtracted {len(clauses)} clauses:")
    for clause in clauses:
        print(f"  {clause.rule_id}")

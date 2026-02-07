#!/usr/bin/env python3
"""
Deriv Regulatory Radar - Production Version
AI-powered DFSA compliance checker for financial advertisements
"""

from flask import Flask, request, jsonify, send_from_directory, render_template
from flask_cors import CORS
from werkzeug.utils import secure_filename
import os
import json
import logging
from datetime import datetime
from pathlib import Path
import base64
import traceback

# Import our modules
from module_slicer import extract_text_from_pdf
from module_chunker import ClauseChunker
from module_ai import LLMExtractor, MockExtractor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize Flask
app = Flask(__name__, 
            static_folder='static',
            template_folder='templates')
CORS(app)

# Configuration
UPLOAD_FOLDER = 'uploads'
RULES_DB_FOLDER = 'rules_db'
ALLOWED_PDF_EXTENSIONS = {'pdf'}
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

# Create directories
Path(UPLOAD_FOLDER).mkdir(exist_ok=True)
Path(RULES_DB_FOLDER).mkdir(exist_ok=True)
Path('static').mkdir(exist_ok=True)

# Database file
RULES_DB_FILE = os.path.join(RULES_DB_FOLDER, 'active_rules.json')

def allowed_file(filename, extensions):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in extensions

def load_rules():
    """Load active rules from database"""
    try:
        if os.path.exists(RULES_DB_FILE):
            with open(RULES_DB_FILE, 'r') as f:
                return json.load(f)
        return []
    except Exception as e:
        logger.error(f"Error loading rules: {e}")
        return []

def save_rules(rules):
    """Save rules to database"""
    try:
        with open(RULES_DB_FILE, 'w') as f:
            json.dump(rules, f, indent=2)
        return True
    except Exception as e:
        logger.error(f"Error saving rules: {e}")
        return False

def extract_text_from_image(image_path):
    """Extract text from image using Mistral Vision (dual keys with rotation)"""
    try:
        import requests
        
        # Get API keys
        mistral_key_1 = os.getenv('MISTRAL_API_KEY_1')
        mistral_key_2 = os.getenv('MISTRAL_API_KEY_2')
        
        # Fallback to legacy key if new keys not set
        if not mistral_key_1 and not mistral_key_2:
            mistral_key_1 = os.getenv('MISTRAL_API_KEY')
        
        if not mistral_key_1 and not mistral_key_2:
            logger.error("No Mistral Vision API keys configured")
            return None
        
        # Encode image to base64
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        # Determine image type
        ext = image_path.rsplit('.', 1)[1].lower()
        mime_type = f"image/{ext if ext != 'jpg' else 'jpeg'}"
        
        # Prepare request
        messages = [
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Extract ALL text from this advertisement image. Include every word, number, and phrase you can see. Return only the extracted text, nothing else."
                    },
                    {
                        "type": "image_url",
                        "image_url": f"data:{mime_type};base64,{image_data}"
                    }
                ]
            }
        ]
        
        # Try Key 1 first
        keys_to_try = [(mistral_key_1, "Key 1"), (mistral_key_2, "Key 2")]
        
        for api_key, key_label in keys_to_try:
            if not api_key:
                continue
                
            try:
                logger.info(f"Trying Mistral Vision {key_label}...")
                
                response = requests.post(
                    "https://api.mistral.ai/v1/chat/completions",
                    headers={
                        "Authorization": f"Bearer {api_key}",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "pixtral-12b-2409",
                        "messages": messages,
                        "temperature": 0.1,
                        "max_tokens": 1000
                    },
                    timeout=30
                )
                
                if response.status_code == 200:
                    result = response.json()
                    extracted_text = result['choices'][0]['message']['content'].strip()
                    logger.info(f"✓ Success with Mistral Vision {key_label}")
                    logger.info(f"Extracted text: {extracted_text[:100]}...")
                    return extracted_text
                else:
                    logger.warning(f"Mistral Vision {key_label} failed: {response.status_code}")
                    
            except Exception as e:
                logger.error(f"Error with Mistral Vision {key_label}: {e}")
                continue
        
        logger.error("All Mistral Vision API keys failed")
        return None
        
    except Exception as e:
        logger.error(f"Error extracting text from image: {e}")
        logger.error(traceback.format_exc())
        return None

def check_compliance(text, rules):
    """
    SMART compliance checking - not over-zealous
    Only applies rules when their context is relevant to the ad
    """
    violations = []
    text_lower = text.lower()
    
    logger.info(f"Checking compliance against {len(rules)} rules")
    
    for rule in rules:
        # --- SMART TRIGGER LOGIC ---
        triggers = rule.get('trigger_keywords', [])
        
        # If rule has specific triggers, check if they're in the text
        if triggers and len(triggers) > 0:
            # Check if at least one trigger keyword is in the ad text
            trigger_hit = any(trigger.lower() in text_lower for trigger in triggers if trigger)
            
            # If no trigger keywords found, skip this rule (not relevant to this ad)
            if not trigger_hit:
                logger.debug(f"Skipping {rule['rule_id']} - triggers {triggers} not found in text")
                continue
            else:
                logger.debug(f"✓ Applying {rule['rule_id']} - trigger '{[t for t in triggers if t.lower() in text_lower][0]}' found")
        
        # --- Check prohibited terms (only if rule is triggered) ---
        for term in rule.get('prohibited_strings', []):
            if not term:  # Skip empty terms
                continue
            if term.lower() in text_lower:
                violations.append({
                    'rule_id': rule['rule_id'],
                    'violation': f'Contains prohibited term: "{term}"',
                    'recommendation': f'Remove or replace the term "{term}" with compliant language',
                    'severity': 'high'
                })
        
        # --- Check required disclosures (only if rule is triggered) ---
        for disclosure in rule.get('required_strings', []):
            if not disclosure:  # Skip empty disclosures
                continue
            
            # Clean disclosure for matching
            clean_disclosure = disclosure.strip('"').strip("'").lower()
            
            # Only flag missing disclosure if this rule was triggered
            if clean_disclosure and clean_disclosure not in text_lower and triggers:
                violations.append({
                    'rule_id': rule['rule_id'],
                    'violation': f'Missing required disclosure',
                    'recommendation': f'Add the required disclosure: "{disclosure}"',
                    'severity': 'medium'
                })
    
    logger.info(f"Found {len(violations)} violations")
    return violations

def generate_compliant_version(original_text, violations):
    """
    Generate compliant version using Gemini with SAFETY BLOCKS
    Handles all Gemini API errors gracefully
    """
    try:
        import google.generativeai as genai
        
        # Get Gemini API keys
        gemini_key_1 = os.getenv('GEMINI_API_KEY_1')
        gemini_key_2 = os.getenv('GEMINI_API_KEY_2')
        
        if not gemini_key_1 and not gemini_key_2:
            logger.error("No Gemini API keys configured for auto-fix")
            return None
        
        # Format violations for prompt
        violations_text = "\n".join([
            f"- {v['violation']} ({v['rule_id']}): {v['recommendation']}"
            for v in violations
        ])
        
        prompt = f"""You are a compliance expert. Rewrite this advertisement to be fully compliant with DFSA regulations.

ORIGINAL TEXT:
{original_text}

VIOLATIONS TO FIX:
{violations_text}

INSTRUCTIONS:
1. Keep the core message and value proposition
2. Fix all violations listed above
3. Add required disclosures if missing
4. Remove or replace prohibited terms
5. Maintain professional tone
6. Return ONLY the compliant text, no explanations

COMPLIANT VERSION:"""

        # Try both keys
        keys_to_try = [(gemini_key_1, "Key 1"), (gemini_key_2, "Key 2")]
        
        for api_key, key_label in keys_to_try:
            if not api_key:
                continue
            
            try:
                logger.info(f"Trying Gemini {key_label} for auto-fix...")
                
                genai.configure(api_key=api_key)
                model = genai.GenerativeModel('gemini-flash-latest')
                
                response = model.generate_content(
                    prompt,
                    generation_config=genai.GenerationConfig(
                        temperature=0.3,
                        max_output_tokens=1000,
                    ),
                    safety_settings=[
                        {
                            "category": "HARM_CATEGORY_HARASSMENT",
                            "threshold": "BLOCK_NONE"
                        },
                        {
                            "category": "HARM_CATEGORY_HATE_SPEECH",
                            "threshold": "BLOCK_NONE"
                        },
                        {
                            "category": "HARM_CATEGORY_SEXUALLY_EXPLICIT",
                            "threshold": "BLOCK_NONE"
                        },
                        {
                            "category": "HARM_CATEGORY_DANGEROUS_CONTENT",
                            "threshold": "BLOCK_NONE"
                        }
                    ]
                )
                
                if response and response.text:
                    compliant_text = response.text.strip()
                    logger.info(f"✓ Auto-fix generated with Gemini {key_label}")
                    return compliant_text
                else:
                    logger.warning(f"Gemini {key_label} returned empty response")
                    
            except Exception as e:
                logger.error(f"Error with Gemini {key_label}: {e}")
                continue
        
        logger.error("All Gemini API keys failed for auto-fix")
        return None
        
    except Exception as e:
        logger.error(f"Error generating compliant version: {e}")
        logger.error(traceback.format_exc())
        return None

# ==================== ROUTES ====================

@app.route('/')
def index():
    """Serve the main application page"""
    return render_template('index.html')

@app.route('/favicon.ico')
def favicon():
    """Serve favicon"""
    return send_from_directory('static', 'favicon.ico', mimetype='image/vnd.microsoft.icon')

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint for deployment platforms"""
    return jsonify({
        'status': 'healthy',
        'version': '3.1',
        'timestamp': datetime.now().isoformat()
    })

@app.route('/api/extract-rules', methods=['POST'])
def extract_rules():
    """Extract rules from PDF using Slicer → Chunker → AI pipeline"""
    try:
        # Validate file
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename, ALLOWED_PDF_EXTENSIONS):
            return jsonify({'success': False, 'error': 'Invalid file type. PDF only.'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        logger.info(f"Processing PDF: {filename}")
        
        # Module 1: Extract text from PDF
        logger.info("Step 1: Extracting text from PDF...")
        raw_text = extract_text_from_pdf(filepath)
        
        if not raw_text:
            os.remove(filepath)
            return jsonify({'success': False, 'error': 'Failed to extract text from PDF'}), 500
        
        logger.info(f"Extracted {len(raw_text)} characters")
        
        # Module 2: Chunk into clauses
        logger.info("Step 2: Chunking into clauses...")
        chunker = ClauseChunker()
        clauses = chunker.chunk_text(raw_text)
        
        if not clauses:
            os.remove(filepath)
            return jsonify({'success': False, 'error': 'No clauses found in PDF'}), 500
        
        logger.info(f"Found {len(clauses)} clauses")
        
        # Module 3: Extract rules using AI
        logger.info("Step 3: Extracting rules with AI...")
        
        use_mock = os.getenv('USE_MOCK', 'false').lower() == 'true'
        
        if use_mock:
            logger.warning("Using MOCK extractor (no API calls)")
            extractor = MockExtractor()
        else:
            extractor = LLMExtractor()
        
        rules = extractor.extract_batch(clauses, max_failures=5)
        
        if not rules:
            os.remove(filepath)
            return jsonify({'success': False, 'error': 'No rules extracted'}), 500
        
        logger.info(f"Extracted {len(rules)} rules")
        
        # Clean up
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'rules': rules,
            'clauses_found': len(clauses),
            'rules_extracted': len(rules)
        })
        
    except Exception as e:
        logger.error(f"Error extracting rules: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/save-rules', methods=['POST'])
def save_rules_endpoint():
    """Save rules to database (prevents duplicates)"""
    try:
        data = request.get_json()
        new_rules = data.get('rules', [])
        
        if not new_rules:
            return jsonify({'success': False, 'error': 'No rules provided'}), 400
        
        # Load existing rules
        existing_rules = load_rules()
        existing_ids = {r['rule_id'] for r in existing_rules}
        
        # Add only new rules (prevent duplicates)
        added_count = 0
        skipped_count = 0
        
        for rule in new_rules:
            if rule['rule_id'] not in existing_ids:
                existing_rules.append(rule)
                existing_ids.add(rule['rule_id'])
                added_count += 1
            else:
                skipped_count += 1
                logger.debug(f"Skipping duplicate: {rule['rule_id']}")
        
        # Save
        if save_rules(existing_rules):
            logger.info(f"Saved {added_count} new rules, skipped {skipped_count} duplicates")
            return jsonify({
                'success': True,
                'added': added_count,
                'skipped': skipped_count,
                'total': len(existing_rules),
                'rules_added_event': True
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to save rules'}), 500
        
    except Exception as e:
        logger.error(f"Error saving rules: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/get-rules', methods=['GET'])
def get_rules():
    """Get all active rules"""
    try:
        rules = load_rules()
        return jsonify({
            'success': True,
            'rules': rules,
            'count': len(rules)
        })
    except Exception as e:
        logger.error(f"Error getting rules: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/delete-rule', methods=['POST'])
def delete_rule():
    """Delete a rule from database"""
    try:
        data = request.get_json()
        rule_id = data.get('rule_id')
        
        if not rule_id:
            return jsonify({'success': False, 'error': 'No rule_id provided'}), 400
        
        rules = load_rules()
        original_count = len(rules)
        
        # Remove rule
        rules = [r for r in rules if r['rule_id'] != rule_id]
        
        if len(rules) == original_count:
            return jsonify({'success': False, 'error': 'Rule not found'}), 404
        
        # Save
        if save_rules(rules):
            logger.info(f"Deleted rule {rule_id}")
            return jsonify({
                'success': True,
                'deleted': rule_id,
                'remaining': len(rules)
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to save changes'}), 500
        
    except Exception as e:
        logger.error(f"Error deleting rule: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/check-ad', methods=['POST'])
def check_ad():
    """Check advertisement for compliance"""
    try:
        # Validate file
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '':
            return jsonify({'success': False, 'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename, ALLOWED_IMAGE_EXTENSIONS):
            return jsonify({'success': False, 'error': 'Invalid file type. Images only.'}), 400
        
        # Save file
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        logger.info(f"Checking ad: {filename}")
        
        # Extract text from image
        extracted_text = extract_text_from_image(filepath)
        
        if not extracted_text:
            os.remove(filepath)
            return jsonify({'success': False, 'error': 'Could not extract text from image'}), 500
        
        # Load rules and check compliance
        rules = load_rules()
        violations = check_compliance(extracted_text, rules)
        
        logger.info(f"Found {len(violations)} violations in {filename}")
        
        # Read image as base64 for preview
        with open(filepath, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        ext = filename.rsplit('.', 1)[1].lower()
        mime_type = f"image/{ext if ext != 'jpg' else 'jpeg'}"
        image_preview = f"data:{mime_type};base64,{image_data}"
        
        # Clean up
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'extracted_text': extracted_text,
            'violations': violations,
            'rules_checked': len(rules),
            'is_compliant': len(violations) == 0,
            'image_preview': image_preview
        })
        
    except Exception as e:
        logger.error(f"Error checking ad: {e}")
        logger.error(traceback.format_exc())
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/recheck-text', methods=['POST'])
def recheck_text():
    """
    Recheck already-extracted text against current rules
    Used when new rules are added to recheck monitored assets
    """
    try:
        data = request.get_json()
        text = data.get('text')
        
        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400
        
        # Load current rules and check compliance
        rules = load_rules()
        violations = check_compliance(text, rules)
        
        logger.info(f"Rechecked text: {len(violations)} violations found")
        
        return jsonify({
            'success': True,
            'violations': violations,
            'rules_checked': len(rules),
            'is_compliant': len(violations) == 0
        })
        
    except Exception as e:
        logger.error(f"Error rechecking text: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/generate-autofix', methods=['POST'])
def autofix():
    """Generate compliant version of violating text"""
    try:
        data = request.get_json()
        original_text = data.get('original_text')
        violations = data.get('violations', [])
        
        if not original_text:
            return jsonify({'success': False, 'error': 'Missing original text'}), 400
        
        logger.info(f"Generating auto-fix for {len(violations)} violations")
        
        # Generate compliant version
        compliant_version = generate_compliant_version(original_text, violations)
        
        if not compliant_version:
            return jsonify({
                'success': False,
                'error': 'Failed to generate compliant version. Please try again or contact support.'
            }), 500
        
        logger.info("✓ Auto-fix generated successfully")
        
        return jsonify({
            'success': True,
            'compliant_version': compliant_version,
            'original_text': original_text
        })
        
    except Exception as e:
        logger.error(f"Error generating auto-fix: {e}")
        logger.error(traceback.format_exc())
        return jsonify({
            'success': False,
            'error': 'An error occurred while generating the compliant version. Please try again.'
        }), 500

if __name__ == '__main__':
    logger.info("="*70)
    logger.info("  Deriv Regulatory Radar - Production Ready")
    logger.info("="*70)
    logger.info("")
    
    # Check API keys
    gemini_configured = bool(os.getenv('GEMINI_API_KEY_1') or os.getenv('GEMINI_API_KEY_2'))
    mistral_configured = bool(os.getenv('MISTRAL_API_KEY_1') or os.getenv('MISTRAL_API_KEY_2') or os.getenv('MISTRAL_API_KEY'))
    
    if gemini_configured:
        logger.info("✓ Gemini API configured")
    else:
        logger.warning("⚠ Gemini API not configured")
    
    if mistral_configured:
        logger.info("✓ Mistral Vision API configured")
    else:
        logger.warning("⚠ Mistral Vision API not configured")
    
    logger.info("")
    logger.info("Starting server...")
    logger.info("")
    logger.info("="*70)
    
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)

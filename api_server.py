#!/usr/bin/env python3
"""
Deriv Regulatory Radar v4.0 - COMPLETE PRODUCTION VERSION
✓ Asset tracking & monitoring dashboard
✓ Active/Inactive status
✓ Platform tags (LinkedIn, Facebook, Instagram, etc.)
✓ Auto-recheck on new rules
✓ Notification system
✓ Auto-fix feature
✓ Before/After comparison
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
import uuid
import shutil

# Import modules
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
ASSETS_DB_FOLDER = 'assets_db'
ALLOWED_PDF_EXTENSIONS = {'pdf'}
ALLOWED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg', 'webp'}

# Create directories
Path(UPLOAD_FOLDER).mkdir(exist_ok=True)
Path(RULES_DB_FOLDER).mkdir(exist_ok=True)
Path(ASSETS_DB_FOLDER).mkdir(exist_ok=True)
Path('static').mkdir(exist_ok=True)
Path('templates').mkdir(exist_ok=True)

# Database files
RULES_DB_FILE = os.path.join(RULES_DB_FOLDER, 'active_rules.json')
ASSETS_DB_FILE = os.path.join(ASSETS_DB_FOLDER, 'tracked_assets.json')
NOTIFICATIONS_FILE = os.path.join(ASSETS_DB_FOLDER, 'notifications.json')

def allowed_file(filename, extensions):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in extensions

# ============================================================================
# RULES DATABASE
# ============================================================================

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

# ============================================================================
# ASSET TRACKING DATABASE
# ============================================================================

def load_assets():
    """Load tracked assets from database"""
    try:
        if os.path.exists(ASSETS_DB_FILE):
            with open(ASSETS_DB_FILE, 'r') as f:
                return json.load(f)
        return []
    except Exception as e:
        logger.error(f"Error loading assets: {e}")
        return []

def save_assets(assets):
    """Save assets to database"""
    try:
        with open(ASSETS_DB_FILE, 'w') as f:
            json.dump(assets, f, indent=2)
        return True
    except Exception as e:
        logger.error(f"Error saving assets: {e}")
        return False

def load_notifications():
    """Load notifications"""
    try:
        if os.path.exists(NOTIFICATIONS_FILE):
            with open(NOTIFICATIONS_FILE, 'r') as f:
                return json.load(f)
        return []
    except Exception as e:
        logger.error(f"Error loading notifications: {e}")
        return []

def save_notifications(notifications):
    """Save notifications"""
    try:
        with open(NOTIFICATIONS_FILE, 'w') as f:
            json.dump(notifications, f, indent=2)
        return True
    except Exception as e:
        logger.error(f"Error saving notifications: {e}")
        return False

def create_notification(asset_id, asset_name, violation_count, is_active):
    """Create a notification for an asset violation"""
    notifications = load_notifications()
    
    severity = "URGENT" if is_active else "WARNING"
    message = f"{'🚨 ACTIVE AD VIOLATES RULES!' if is_active else '⚠️ Ad needs update'} - {asset_name} has {violation_count} violation(s)"
    
    notification = {
        'id': str(uuid.uuid4()),
        'asset_id': asset_id,
        'asset_name': asset_name,
        'severity': severity,
        'message': message,
        'violation_count': violation_count,
        'is_active': is_active,
        'created_at': datetime.now().isoformat(),
        'read': False
    }
    
    notifications.insert(0, notification)
    save_notifications(notifications)
    logger.info(f"Created {severity} notification for {asset_name}")
    return notification

def recheck_all_assets(rules):
    """AUTO-RECHECK all tracked assets when rules change"""
    assets = load_assets()
    
    if not assets:
        return
    
    logger.info(f"Rechecking {len(assets)} tracked assets with {len(rules)} rules...")
    
    for asset in assets:
        old_violation_count = len(asset.get('violations', []))
        
        # Recheck compliance
        violations = check_compliance(asset['extracted_text'], rules)
        asset['violations'] = violations
        asset['is_compliant'] = len(violations) == 0
        asset['last_checked'] = datetime.now().isoformat()
        asset['rules_version'] = len(rules)
        
        # Create notification if NEW violations found
        new_violation_count = len(violations)
        if new_violation_count > old_violation_count and new_violation_count > 0:
            create_notification(
                asset['id'],
                asset['name'],
                new_violation_count,
                asset.get('is_active', False)
            )
            logger.info(f"  ⚠️ {asset['name']}: {old_violation_count} → {new_violation_count} violations")
        else:
            logger.info(f"  ✓ {asset['name']}: {new_violation_count} violations")
    
    save_assets(assets)
    logger.info(f"✓ Recheck complete")

# ============================================================================
# IMAGE TEXT EXTRACTION
# ============================================================================

def extract_text_from_image(image_path):
    """Extract text from image using Mistral Vision"""
    try:
        import requests
        
        mistral_key_1 = os.getenv('MISTRAL_API_KEY_1')
        mistral_key_2 = os.getenv('MISTRAL_API_KEY_2')
        
        if not mistral_key_1 and not mistral_key_2:
            mistral_key_1 = os.getenv('MISTRAL_API_KEY')
        
        if not mistral_key_1 and not mistral_key_2:
            logger.error("No Mistral Vision API keys configured")
            return None
        
        with open(image_path, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        ext = image_path.rsplit('.', 1)[1].lower()
        mime_type = f"image/{ext if ext != 'jpg' else 'jpeg'}"
        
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
        return None

# ============================================================================
# COMPLIANCE CHECKING
# ============================================================================

def check_compliance(text, rules):
    """Smart compliance checking"""
    violations = []
    text_lower = text.lower()
    
    logger.info(f"Checking compliance against {len(rules)} rules")
    
    for rule in rules:
        triggers = rule.get('trigger_keywords', [])
        
        if triggers and len(triggers) > 0:
            trigger_hit = any(trigger.lower() in text_lower for trigger in triggers if trigger)
            
            if not trigger_hit:
                continue
        
        for term in rule.get('prohibited_strings', []):
            if not term:
                continue
            if term.lower() in text_lower:
                violations.append({
                    'rule_id': rule['rule_id'],
                    'violation': f'Contains prohibited term: "{term}"',
                    'recommendation': f'Remove or replace "{term}"',
                    'severity': 'high'
                })
        
        for disclosure in rule.get('required_strings', []):
            if not disclosure:
                continue
            
            clean_disclosure = disclosure.strip('"').strip("'").lower()
            
            if clean_disclosure and clean_disclosure not in text_lower and triggers:
                violations.append({
                    'rule_id': rule['rule_id'],
                    'violation': f'Missing required disclosure',
                    'recommendation': f'Add: "{disclosure}"',
                    'severity': 'medium'
                })
    
    logger.info(f"Found {len(violations)} violations")
    return violations

# ============================================================================
# AUTO-FIX GENERATION
# ============================================================================

def generate_compliant_version(original_text, violations):
    """Generate compliant version using Gemini"""
    try:
        import google.generativeai as genai
        
        gemini_key_1 = os.getenv('GEMINI_API_KEY_1')
        gemini_key_2 = os.getenv('GEMINI_API_KEY_2')
        
        api_key = gemini_key_1 or gemini_key_2
        
        if not api_key:
            logger.error("No Gemini API key configured")
            return generate_fallback_compliant_version(original_text, violations)
        
        violation_summary = "\n".join([
            f"- {v['violation']} ({v.get('rule_id', 'N/A')})"
            for v in violations[:5]
        ])
        
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel('gemini-flash-latest')
        
        prompt = f"""You are a DFSA compliance expert. Rewrite this advertisement text to be fully compliant.

ORIGINAL TEXT (NON-COMPLIANT):
{original_text}

VIOLATIONS DETECTED:
{violation_summary}

REQUIREMENTS:
1. Remove ALL prohibited terms (guaranteed, risk-free, zero risk, etc.)
2. Add required DFSA risk warnings
3. Maintain professional marketing tone
4. Keep the core message but make it compliant
5. Add this standard disclaimer: "This financial product may not be suitable for all investors. You may lose all or part of your investment."

Return ONLY the rewritten compliant text. No explanations, no preamble."""

        safety_settings = [
            {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
            {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"}
        ]
        
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                temperature=0.3,
                max_output_tokens=800,
            ),
            safety_settings=safety_settings
        )
        
        if not response.parts:
            return generate_fallback_compliant_version(original_text, violations)
        
        return response.text.strip()
        
    except Exception as e:
        logger.error(f"Error generating compliant version: {e}")
        return generate_fallback_compliant_version(original_text, violations)

def generate_fallback_compliant_version(original_text, violations):
    """Fallback compliant version"""
    compliant_text = original_text
    
    prohibited_terms = [
        ('guaranteed returns', 'potential growth opportunities'),
        ('guaranteed profits', 'investment opportunities'),
        ('guaranteed', 'potential'),
        ('risk-free', 'managed risk'),
        ('zero risk', 'carefully managed'),
        ('cannot lose', 'aim to protect'),
        ('no risk', 'risk-managed'),
        ('100% safe', 'carefully structured'),
        ('get rich quick', 'growth potential'),
        ('easy money', 'investment opportunities')
    ]
    
    for old, new in prohibited_terms:
        compliant_text = compliant_text.replace(old, new)
        compliant_text = compliant_text.replace(old.upper(), new.upper())
        compliant_text = compliant_text.replace(old.title(), new.title())
    
    disclaimer = "\n\nDISCLAIMER: This financial product may not be suitable for all investors. You may lose all or part of your investment. Past performance is not indicative of future results."
    
    if 'disclaimer' not in compliant_text.lower():
        compliant_text += disclaimer
    
    return compliant_text

# ============================================================================
# API HEALTH CHECK
# ============================================================================

def check_api_health():
    """Check API health"""
    health_status = {
        'gemini': 'unknown',
        'mistral_vision': 'unknown',
        'openrouter': 'unknown'
    }
    
    # Gemini
    try:
        import google.generativeai as genai
        gemini_key = os.getenv('GEMINI_API_KEY_1') or os.getenv('GEMINI_API_KEY_2')
        if gemini_key:
            genai.configure(api_key=gemini_key)
            model = genai.GenerativeModel('gemini-flash-latest')
            
            safety_settings = [
                {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_NONE"},
                {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_NONE"}
            ]
            
            response = model.generate_content(
                "test",
                generation_config={'max_output_tokens': 5},
                safety_settings=safety_settings
            )
            
            health_status['gemini'] = 'online' if response and response.parts else 'error'
        else:
            health_status['gemini'] = 'not_configured'
    except Exception as e:
        logger.error(f"Gemini health check failed: {e}")
        health_status['gemini'] = 'offline'
    
    # Mistral
    try:
        import requests
        mistral_key = os.getenv('MISTRAL_API_KEY_1') or os.getenv('MISTRAL_API_KEY_2') or os.getenv('MISTRAL_API_KEY')
        if mistral_key:
            response = requests.get(
                'https://api.mistral.ai/v1/models',
                headers={'Authorization': f'Bearer {mistral_key}'},
                timeout=5
            )
            health_status['mistral_vision'] = 'online' if response.status_code == 200 else 'error'
        else:
            health_status['mistral_vision'] = 'not_configured'
    except Exception as e:
        health_status['mistral_vision'] = 'offline'
    
    openrouter_key = os.getenv('OPENROUTER_API_KEY')
    health_status['openrouter'] = 'configured' if openrouter_key and 'your_' not in openrouter_key else 'not_configured'
    
    return health_status

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/')
def index():
    """Serve frontend"""
    try:
        return render_template('index.html')
    except:
        try:
            return send_from_directory('.', 'index.html')
        except:
            return jsonify({'error': 'Frontend not found'}), 404

@app.route('/favicon.ico')
def favicon():
    """Serve favicon"""
    try:
        return send_from_directory('static', 'favicon.svg')
    except:
        return '', 204

@app.route('/api/health', methods=['GET'])
def health():
    """System health check"""
    try:
        api_status = check_api_health()
        rules = load_rules()
        assets = load_assets()
        
        is_healthy = (
            api_status['gemini'] == 'online' and 
            api_status['mistral_vision'] == 'online'
        )
        
        return jsonify({
            'success': True,
            'status': 'healthy' if is_healthy else 'degraded',
            'api_status': api_status,
            'active_rules': len(rules),
            'tracked_assets': len(assets),
            'timestamp': datetime.now().isoformat()
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'status': 'error',
            'error': str(e)
        }), 500

@app.route('/api/extract-rules', methods=['POST'])
def extract_rules():
    """Extract rules from PDF"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '' or not allowed_file(file.filename, ALLOWED_PDF_EXTENSIONS):
            return jsonify({'success': False, 'error': 'Invalid file'}), 400
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        logger.info(f"Processing PDF: {filename}")
        
        text = extract_text_from_pdf(filepath)
        if not text:
            os.remove(filepath)
            return jsonify({'success': False, 'error': 'Could not extract text'}), 500
        
        chunker = ClauseChunker()
        clauses = chunker.chunk_text(text)
        
        if not clauses:
            os.remove(filepath)
            return jsonify({'success': False, 'error': 'No rules found'}), 500
        
        use_mock = os.getenv('USE_MOCK', 'false').lower() == 'true'
        extractor = MockExtractor() if use_mock else LLMExtractor()
        
        rules = extractor.extract_batch(clauses[:20])
        
        os.remove(filepath)
        
        return jsonify({
            'success': True,
            'rules': rules,
            'extracted_from': filename,
            'extraction_date': datetime.now().isoformat()
        })
        
    except Exception as e:
        logger.error(f"Error extracting rules: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/save-rules', methods=['POST'])
def save_rules_endpoint():
    """Save rules with duplicate prevention and AUTO-RECHECK"""
    try:
        data = request.get_json()
        new_rules = data.get('rules', [])
        
        if not new_rules:
            return jsonify({'success': False, 'error': 'No rules provided'}), 400
        
        existing_rules = load_rules()
        existing_ids = {rule['rule_id'] for rule in existing_rules}
        
        added_count = 0
        skipped_count = 0
        
        for rule in new_rules:
            if rule['rule_id'] not in existing_ids:
                rule['approved_date'] = datetime.now().isoformat()
                existing_rules.append(rule)
                existing_ids.add(rule['rule_id'])
                added_count += 1
            else:
                skipped_count += 1
        
        if save_rules(existing_rules):
            # AUTO-RECHECK when new rules added
            if added_count > 0:
                recheck_all_assets(existing_rules)
            
            return jsonify({
                'success': True,
                'added': added_count,
                'skipped': skipped_count,
                'total': len(existing_rules),
                'rules_added_event': True
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to save'}), 500
        
    except Exception as e:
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
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/delete-rule', methods=['POST'])
def delete_rule():
    """Delete a rule"""
    try:
        data = request.get_json()
        rule_id = data.get('rule_id')
        
        if not rule_id:
            return jsonify({'success': False, 'error': 'No rule_id'}), 400
        
        rules = load_rules()
        original_count = len(rules)
        rules = [r for r in rules if r['rule_id'] != rule_id]
        
        if len(rules) == original_count:
            return jsonify({'success': False, 'error': 'Rule not found'}), 404
        
        if save_rules(rules):
            recheck_all_assets(rules)
            
            return jsonify({
                'success': True,
                'deleted': rule_id,
                'remaining': len(rules)
            })
        else:
            return jsonify({'success': False, 'error': 'Failed to save'}), 500
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/check-ad', methods=['POST'])
def check_ad():
    """Check advertisement - WITH OPTIONAL TRACKING"""
    try:
        if 'file' not in request.files:
            return jsonify({'success': False, 'error': 'No file provided'}), 400
        
        file = request.files['file']
        
        if file.filename == '' or not allowed_file(file.filename, ALLOWED_IMAGE_EXTENSIONS):
            return jsonify({'success': False, 'error': 'Invalid file type'}), 400
        
        # Get optional tracking parameters
        track_asset = request.form.get('track_asset', 'false').lower() == 'true'
        asset_name = request.form.get('asset_name', file.filename)
        is_active = request.form.get('is_active', 'false').lower() == 'true'
        platforms = request.form.get('platforms', '')
        
        filename = secure_filename(file.filename)
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)
        
        logger.info(f"Checking ad: {filename}")
        
        extracted_text = extract_text_from_image(filepath)
        
        if not extracted_text:
            os.remove(filepath)
            return jsonify({'success': False, 'error': 'Could not extract text'}), 500
        
        rules = load_rules()
        violations = check_compliance(extracted_text, rules)
        
        # Read image for preview
        with open(filepath, 'rb') as f:
            image_data = base64.b64encode(f.read()).decode('utf-8')
        
        ext = filename.rsplit('.', 1)[1].lower()
        mime_type = f"image/{ext if ext != 'jpg' else 'jpeg'}"
        image_preview = f"data:{mime_type};base64,{image_data}"
        
        result = {
            'success': True,
            'extracted_text': extracted_text,
            'violations': violations,
            'rules_checked': len(rules),
            'is_compliant': len(violations) == 0,
            'image_preview': image_preview
        }
        
        # TRACK ASSET if requested
        if track_asset:
            asset_id = str(uuid.uuid4())
            
            perm_filename = f"{asset_id}.{ext}"
            perm_filepath = os.path.join(ASSETS_DB_FOLDER, perm_filename)
            
            shutil.copy(filepath, perm_filepath)
            
            asset = {
                'id': asset_id,
                'name': asset_name,
                'filename': perm_filename,
                'extracted_text': extracted_text,
                'violations': violations,
                'is_compliant': len(violations) == 0,
                'is_active': is_active,
                'platforms': [p.strip() for p in platforms.split(',') if p.strip()],
                'rules_version': len(rules),
                'added_date': datetime.now().isoformat(),
                'last_checked': datetime.now().isoformat(),
                'image_data': image_preview
            }
            
            assets = load_assets()
            assets.append(asset)
            save_assets(assets)
            
            logger.info(f"Added {asset_name} to monitoring (Active: {is_active})")
            
            if len(violations) > 0:
                create_notification(asset_id, asset_name, len(violations), is_active)
            
            result['asset_id'] = asset_id
            result['tracked'] = True
        
        os.remove(filepath)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error checking ad: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# MONITORING DASHBOARD ENDPOINTS
# ============================================================================

@app.route('/api/assets/get-all', methods=['GET'])
def get_all_assets():
    """Get all tracked assets"""
    try:
        assets = load_assets()
        return jsonify({
            'success': True,
            'assets': assets,
            'count': len(assets)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/assets/update-status', methods=['POST'])
def update_asset_status():
    """Toggle asset active/inactive status"""
    try:
        data = request.get_json()
        asset_id = data.get('asset_id')
        is_active = data.get('is_active')
        
        if asset_id is None or is_active is None:
            return jsonify({'success': False, 'error': 'Missing parameters'}), 400
        
        assets = load_assets()
        asset = next((a for a in assets if a['id'] == asset_id), None)
        
        if not asset:
            return jsonify({'success': False, 'error': 'Asset not found'}), 404
        
        asset['is_active'] = is_active
        save_assets(assets)
        
        if is_active and not asset.get('is_compliant', True):
            create_notification(
                asset_id,
                asset['name'],
                len(asset.get('violations', [])),
                True
            )
        
        logger.info(f"Updated {asset['name']} status: {'ACTIVE' if is_active else 'INACTIVE'}")
        
        return jsonify({'success': True, 'asset': asset})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/assets/delete', methods=['POST'])
def delete_asset():
    """Delete tracked asset"""
    try:
        data = request.get_json()
        asset_id = data.get('asset_id')
        
        if not asset_id:
            return jsonify({'success': False, 'error': 'No asset_id'}), 400
        
        assets = load_assets()
        asset = next((a for a in assets if a['id'] == asset_id), None)
        
        if not asset:
            return jsonify({'success': False, 'error': 'Asset not found'}), 404
        
        try:
            image_path = os.path.join(ASSETS_DB_FOLDER, asset['filename'])
            if os.path.exists(image_path):
                os.remove(image_path)
        except:
            pass
        
        assets = [a for a in assets if a['id'] != asset_id]
        save_assets(assets)
        
        logger.info(f"Deleted asset: {asset['name']}")
        
        return jsonify({'success': True, 'deleted': asset_id})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notifications/get-all', methods=['GET'])
def get_notifications():
    """Get all notifications"""
    try:
        notifications = load_notifications()
        unread_count = len([n for n in notifications if not n.get('read', False)])
        
        return jsonify({
            'success': True,
            'notifications': notifications,
            'unread_count': unread_count
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notifications/mark-read', methods=['POST'])
def mark_notification_read():
    """Mark notification as read"""
    try:
        data = request.get_json()
        notification_id = data.get('notification_id')
        
        if not notification_id:
            return jsonify({'success': False, 'error': 'No notification_id'}), 400
        
        notifications = load_notifications()
        notification = next((n for n in notifications if n['id'] == notification_id), None)
        
        if notification:
            notification['read'] = True
            save_notifications(notifications)
        
        return jsonify({'success': True})
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/notifications/clear-all', methods=['POST'])
def clear_all_notifications():
    """Clear all notifications"""
    try:
        save_notifications([])
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/recheck-text', methods=['POST'])
def recheck_text():
    """Recheck text against current rules"""
    try:
        data = request.get_json()
        text = data.get('text')
        
        if not text:
            return jsonify({'success': False, 'error': 'No text provided'}), 400
        
        rules = load_rules()
        violations = check_compliance(text, rules)
        
        return jsonify({
            'success': True,
            'violations': violations,
            'rules_checked': len(rules),
            'is_compliant': len(violations) == 0
        })
        
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/generate-autofix', methods=['POST'])
def autofix():
    """Generate compliant version"""
    try:
        data = request.get_json()
        original_text = data.get('original_text')
        violations = data.get('violations', [])
        
        if not original_text:
            return jsonify({'success': False, 'error': 'Missing text'}), 400
        
        logger.info(f"Generating auto-fix for {len(violations)} violations")
        
        compliant_version = generate_compliant_version(original_text, violations)
        
        if not compliant_version:
            return jsonify({'success': False, 'error': 'Failed to generate'}), 500
        
        return jsonify({
            'success': True,
            'compliant_version': compliant_version,
            'original_text': original_text
        })
        
    except Exception as e:
        logger.error(f"Error generating auto-fix: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    logger.info("="*70)
    logger.info("  Deriv Regulatory Radar v4.0 - MONITORING DASHBOARD")
    logger.info("="*70)
    logger.info("")
    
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
    logger.info("Starting server on http://localhost:5000")
    logger.info("Open: http://localhost:5000/")
    logger.info("")
    logger.info("="*70)
    
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=True)
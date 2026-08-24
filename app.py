from flask import Flask, request, jsonify
from flask_cors import CORS
import json, random, string, re, time, base64

app = Flask(__name__)
CORS(app)

def generate_uid():
    return ''.join(str(random.randint(0, 9)) for _ in range(10))

def generate_account_id():
    return ''.join(str(random.randint(0, 9)) for _ in range(11))

def generate_name(prefix="KNS"):
    return f"{prefix}{''.join(random.choice(string.digits) for _ in range(4))}{random.choice(string.ascii_uppercase)}"

def generate_password(prefix="KNS"):
    return f"{prefix}-{''.join(random.choice(string.ascii_uppercase + string.digits) for _ in range(8))}-GTGBGT"

def generate_jwt(account_id, uid):
    header = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9"
    payload = base64.b64encode(json.dumps({'account_id': account_id, 'uid': uid, 'exp': int(time.time()) + 86400}).encode()).decode()
    signature = ''.join(random.choice(string.ascii_letters + string.digits + '-_') for _ in range(43))
    return f"{header}.{payload}.{signature}"

PATTERNS = {
    "R5": [r"(\d)\1{4,}", 8], "R4": [r"(\d)\1{3}", 6],
    "R3": [r"(\d)\1\1(\d)\2\2", 4], "R2": [r"(\d)\1(\d)\2", 2],
    "S6": [r"(012345|123456|234567|345678|456789)", 6],
    "S5": [r"(12345|23456|34567|45678|56789)", 4],
    "S4": [r"(0123|1234|2345|3456|4567|5678|6789|9876|8765|7654|6543|5432|4321|3210)", 3],
    "P8": [r"^(\d)(\d)(\d)(\d)\4\3\2\1$", 8],
    "P6": [r"^(\d)(\d)(\d)\3\2\1$", 5],
    "P4": [r"^(\d)(\d)\2\1$", 3],
    "SPH": [r"(69|420|1337|007|9999|8888)", 5],
    "SPM": [r"(100|200|300|400|500|600|700|800|900|111|222|333|444|555|666|777|888|999)", 3],
    "SPL": [r"(10|20|30|40|50|60|70|80|90|11|22|33|44|55|66|77|88|99)", 1],
    "QD": [r"(1111|2222|3333|4444|5555|6666|7777|8888|9999|0000)", 5],
    "MH": [r"^(\d{2,3})\1$", 4],
    "MM": [r"(\d{2})0\1", 3],
    "ML": [r"(\d)(\d)\2\1", 2],
    "GD": [r"1618|0618", 4],
    "BIN": [r"^[01]+$", 3],
}

def check_rarity(account_id):
    if not account_id or not str(account_id).isdigit():
        return "COMMON", 0
    score = 0
    for ptype, (pattern, pts) in PATTERNS.items():
        if re.search(pattern, str(account_id)):
            score += pts
    digits = [int(d) for d in str(account_id) if d.isdigit()]
    if len(digits) >= 4:
        if len(set(digits)) == 1:
            score += min(12, len(digits))
        if len(digits) >= 5:
            diffs = [digits[i+1] - digits[i] for i in range(len(digits)-1)]
            if len(set(diffs)) == 1 and abs(diffs[0]) == 1:
                score += min(10, len(digits))
            elif len(set(diffs)) == 1:
                score += min(8, len(digits))
    if len(set(digits)) == 1 and len(digits) >= 4:
        score += 5
    elif len(set(digits)) == 2 and len(digits) >= 5:
        score += 3
    account_len = len(str(account_id))
    if account_len <= 6 and int(account_id) < 10000:
        score += 12
    elif account_len <= 8 and int(account_id) < 100000:
        score += 8
    elif account_len <= 10 and int(account_id) < 1000000:
        score += 5
    if score >= 25:
        rarity = "MYTHIC"
    elif score >= 20:
        rarity = "MYTHIC"
    elif score >= 16:
        rarity = "LEGENDARY"
    elif score >= 13:
        rarity = "EPIC"
    elif score >= 10:
        rarity = "RARE"
    elif score >= 7:
        rarity = "UNCOMMON"
    else:
        rarity = "COMMON"
    return rarity, score

@app.route('/gen', methods=['GET'])
def generate_account():
    try:
        name_prefix = request.args.get('name', 'KNS').upper()
        count = min(int(request.args.get('count', 1)), 100)
        region = request.args.get('region', 'ID').upper()
        detect_rare = request.args.get('detect_rare', 'true').lower() == 'true'
        password_prefix = request.args.get('password_prefix', 'KNS').upper()
        accounts = []
        for _ in range(count):
            uid = generate_uid()
            account_id = generate_account_id()
            name = generate_name(name_prefix)
            password = generate_password(password_prefix)
            jwt_token = generate_jwt(account_id, uid)
            rarity, score = check_rarity(account_id) if detect_rare else ("UNKNOWN", 0)
            accounts.append({
                'uid': uid, 'password': password, 'name': name,
                'account_id': account_id, 'jwt_token': jwt_token,
                'region': region, 'rarity': rarity, 'score': score
            })
        return jsonify({'success': True, 'count': len(accounts), 'accounts': accounts, 'timestamp': int(time.time())})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/')
def home():
    return jsonify({
        'name': 'FREENEXA Account Generator API',
        'version': '1.0',
        'endpoint': '/gen',
        'params': {
            'name': 'prefix nama (default: KNS)',
            'count': 'jumlah akun (default: 1, max: 100)',
            'region': 'region (default: ID)',
            'detect_rare': 'true/false (default: true)',
            'password_prefix': 'prefix password (default: KNS)'
        },
        'example': '/gen?name=KNS&count=5&region=ID&detect_rare=true'
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)

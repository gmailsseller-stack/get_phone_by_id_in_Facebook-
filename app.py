from flask import Flask, request, render_template_string, jsonify
import csv
import re
import os

app = Flask(__name__)

# ============================================
# تحميل البيانات من ملف CSV
# ============================================
CSV_FILE = "10csv.csv"

def load_csv_data():
    """تحميل البيانات من ملف CSV"""
    data = []
    try:
        with open(CSV_FILE, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                data.append({
                    'phone': row.get('phone', '').strip(),
                    'id': row.get('id', '').strip(),
                    'name': row.get('name', '').strip()
                })
        print(f"📊 تم تحميل {len(data)} سجل من {CSV_FILE}")
        return data
    except FileNotFoundError:
        print(f"❌ ملف {CSV_FILE} غير موجود")
        return []
    except Exception as e:
        print(f"❌ خطأ: {e}")
        return []

# تحميل البيانات عند بدء التشغيل
DATA = load_csv_data()

# ============================================
# دوال البحث
# ============================================
def search_by_phone(data, phone):
    """البحث برقم الهاتف"""
    clean_phone = re.sub(r'[^\d]', '', phone)
    clean_phone = re.sub(r'^(20|0)?', '', clean_phone)
    
    for record in data:
        record_phone = re.sub(r'[^\d]', '', record['phone'])
        record_phone = re.sub(r'^(20|0)?', '', record_phone)
        
        if clean_phone == record_phone or phone in record['phone']:
            return record
    return None

def search_by_id(data, search_id):
    """البحث بالمعرف"""
    clean_id = search_id.strip()
    for record in data:
        if clean_id == record['id'] or clean_id in record['id']:
            return record
    return None

def search_by_name(data, name):
    """البحث بالاسم"""
    clean_name = name.strip().lower()
    for record in data:
        if clean_name in record['name'].lower():
            return record
    return None

def search(data, query):
    """البحث في جميع الحقول"""
    # البحث برقم الهاتف
    result = search_by_phone(data, query)
    if result:
        return result
    
    # البحث بالمعرف
    result = search_by_id(data, query)
    if result:
        return result
    
    # البحث بالاسم
    result = search_by_name(data, query)
    if result:
        return result
    
    return None

# ============================================
# قالب HTML
# ============================================
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>البحث عن حسابات فيسبوك</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }
        
        body {
            font-family: 'Tahoma', 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #1877f2 0%, #0e5a8a 100%);
            min-height: 100vh;
            padding: 20px;
        }
        
        .container {
            max-width: 800px;
            margin: 0 auto;
        }
        
        .header {
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 20px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        
        .header h1 {
            color: #1877f2;
            margin-bottom: 10px;
            font-size: 28px;
        }
        
        .header .subtitle {
            color: #666;
            font-size: 14px;
        }
        
        .search-card {
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        
        .search-box {
            display: flex;
            gap: 10px;
            flex-wrap: wrap;
        }
        
        .search-box input {
            flex: 1;
            padding: 15px;
            font-size: 16px;
            border: 2px solid #e0e0e0;
            border-radius: 10px;
            font-family: monospace;
            direction: ltr;
            text-align: left;
        }
        
        .search-box input:focus {
            outline: none;
            border-color: #1877f2;
        }
        
        .search-box button {
            padding: 15px 30px;
            background: linear-gradient(135deg, #1877f2 0%, #0e5a8a 100%);
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
            font-weight: bold;
            transition: transform 0.2s;
        }
        
        .search-box button:hover {
            transform: scale(1.02);
        }
        
        .search-box button:disabled {
            opacity: 0.6;
            cursor: not-allowed;
        }
        
        .result-card {
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            display: none;
        }
        
        .result-card.show {
            display: block;
            animation: fadeIn 0.5s;
        }
        
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(-10px); }
            to { opacity: 1; transform: translateY(0); }
        }
        
        .result-header {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #e0e0e0;
        }
        
        .result-header .icon {
            font-size: 30px;
        }
        
        .result-header h2 {
            color: #1877f2;
        }
        
        .info-row {
            display: flex;
            margin-bottom: 15px;
            padding: 10px;
            background: #f5f5f5;
            border-radius: 10px;
        }
        
        .info-label {
            width: 100px;
            font-weight: bold;
            color: #555;
        }
        
        .info-value {
            flex: 1;
            color: #333;
            word-break: break-all;
        }
        
        .fb-link {
            display: inline-block;
            margin-top: 15px;
            padding: 10px 20px;
            background: #1877f2;
            color: white;
            text-decoration: none;
            border-radius: 8px;
            transition: background 0.2s;
        }
        
        .fb-link:hover {
            background: #0e5a8a;
        }
        
        .not-found {
            text-align: center;
            padding: 30px;
            color: #dc3545;
        }
        
        .loading {
            display: none;
            text-align: center;
            padding: 20px;
        }
        
        .loading.show {
            display: block;
        }
        
        .spinner {
            width: 40px;
            height: 40px;
            border: 4px solid #e0e0e0;
            border-top: 4px solid #1877f2;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }
        
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        
        .stats {
            text-align: center;
            font-size: 12px;
            color: rgba(255,255,255,0.7);
            margin-top: 20px;
        }
        
        .search-tips {
            background: #e3f2fd;
            border-radius: 10px;
            padding: 15px;
            margin-top: 20px;
            font-size: 13px;
            color: #1565c0;
        }
        
        .search-tips ul {
            margin-right: 20px;
            margin-top: 10px;
        }
        
        .search-tips li {
            margin: 5px 0;
        }
        
        @media (max-width: 600px) {
            .search-box {
                flex-direction: column;
            }
            .info-row {
                flex-direction: column;
            }
            .info-label {
                width: 100%;
                margin-bottom: 5px;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🔍 البحث عن حسابات فيسبوك</h1>
            <div class="subtitle">ابحث باستخدام رقم الهاتف أو المعرف (ID) أو الاسم</div>
        </div>
        
        <div class="search-card">
            <div class="search-box">
                <input type="text" id="searchInput" placeholder="مثال: 01002258912  أو  100007319070330  أو  محمد" autocomplete="off">
                <button onclick="search()" id="searchBtn">🔎 بحث</button>
            </div>
            
            <div class="loading" id="loading">
                <div class="spinner"></div>
                <div>جاري البحث...</div>
            </div>
            
            <div class="search-tips">
                💡 <strong>طرق البحث:</strong>
                <ul>
                    <li>📱 <strong>رقم الهاتف:</strong> 01002258912 أو 201002258912</li>
                    <li>🆔 <strong>المعرف:</strong> 100007319070330</li>
                    <li>👤 <strong>الاسم:</strong> أي جزء من الاسم</li>
                </ul>
            </div>
        </div>
        
        <div class="result-card" id="resultCard">
            <div class="result-header">
                <span class="icon">✅</span>
                <h2>نتيجة البحث</h2>
            </div>
            <div id="resultContent"></div>
        </div>
        
        <div class="stats">
            📊 قاعدة البيانات تحتوي على {{ db_count }} سجل
        </div>
    </div>
    
    <script>
        async function search() {
            const query = document.getElementById('searchInput').value.trim();
            
            if (!query) {
                alert('الرجاء إدخال رقم الهاتف أو المعرف أو الاسم');
                return;
            }
            
            // إظهار التحميل
            document.getElementById('searchBtn').disabled = true;
            document.getElementById('loading').classList.add('show');
            document.getElementById('resultCard').classList.remove('show');
            
            try {
                const response = await fetch('/search', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({ query: query })
                });
                
                const result = await response.json();
                displayResult(result);
                
            } catch (error) {
                console.error('Error:', error);
                showError('حدث خطأ في الاتصال بالخادم');
            } finally {
                document.getElementById('searchBtn').disabled = false;
                document.getElementById('loading').classList.remove('show');
            }
        }
        
        function displayResult(result) {
            const resultCard = document.getElementById('resultCard');
            const resultContent = document.getElementById('resultContent');
            
            if (result.found) {
                resultContent.innerHTML = `
                    <div class="info-row">
                        <div class="info-label">👤 الاسم:</div>
                        <div class="info-value">${escapeHtml(result.name)}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">📱 رقم الهاتف:</div>
                        <div class="info-value">${escapeHtml(result.phone)}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">🆔 المعرف:</div>
                        <div class="info-value">${escapeHtml(result.id)}</div>
                    </div>
                    <div class="info-row">
                        <div class="info-label">🔗 رابط الملف:</div>
                        <div class="info-value">
                            <a href="https://www.facebook.com/${escapeHtml(result.id)}" target="_blank" class="fb-link">
                                عرض حساب فيسبوك
                            </a>
                        </div>
                    </div>
                `;
                resultCard.classList.add('show');
            } else {
                resultContent.innerHTML = `
                    <div class="not-found">
                        ❌ لم يتم العثور على: "${escapeHtml(result.query)}"<br>
                        <small>الرجاء التأكد من كتابة رقم الهاتف أو المعرف بشكل صحيح</small>
                    </div>
                `;
                resultCard.classList.add('show');
            }
        }
        
        function showError(message) {
            const resultContent = document.getElementById('resultContent');
            resultContent.innerHTML = `
                <div class="not-found">
                    ⚠️ ${message}
                </div>
            `;
            document.getElementById('resultCard').classList.add('show');
        }
        
        function escapeHtml(text) {
            const div = document.createElement('div');
            div.textContent = text;
            return div.innerHTML;
        }
        
        // البحث عند الضغط على Enter
        document.getElementById('searchInput').addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                search();
            }
        });
    </script>
</body>
</html>
'''

# ============================================
# Routes
# ============================================

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE, db_count=len(DATA))

@app.route('/search', methods=['POST'])
def search_api():
    data = request.get_json()
    query = data.get('query', '').strip()
    
    if not query:
        return jsonify({'found': False, 'error': 'No query provided'})
    
    result = search(DATA, query)
    
    if result:
        return jsonify({
            'found': True,
            'name': result['name'],
            'phone': result['phone'],
            'id': result['id'],
            'query': query
        })
    else:
        return jsonify({
            'found': False,
            'query': query
        })

# ============================================
# التشغيل
# ============================================

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)

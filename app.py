from flask import Flask, request, render_template_string, jsonify
import csv
import re
import os
import io
import requests
import json
from pathlib import Path

app = Flask(__name__)

# ============================================
# إعدادات Google Drive
# ============================================
# المجلد الرئيسي الذي يحتوي على المجلدات الفرعية (010, 011, 012, 015)
MAIN_FOLDER_ID = "1YZbKNRyFbgPHHFoSWME0GP0EAWRjj-Wm"

# قائمة المجلدات الفرعية المطلوبة
SUB_FOLDERS = {
    '010': '010',  # اسم المجلد الفرعي
    '011': '011',
    '012': '012',
    '015': '015'
}

# ============================================
# دوال تحميل البيانات من Google Drive
# ============================================

def get_folder_id_by_name(parent_id, folder_name):
    """الحصول على ID مجلد فرعي باسم معين"""
    # هذه دالة مساعدة - قد تحتاج إلى API key
    # للتبسيط، سنستخدم بنية ثابتة للمجلدات
    # يمكنك إضافة الـ IDs الفعلية هنا بعد معرفتها
    
    # مثال: اذا عرفت الـ IDs، ضعها هنا
    folder_ids = {
        '010': '1Wgx...',  # ضع الـ ID الفعلي لمجلد 010
        '011': '',  # ضع الـ ID الفعلي لمجلد 011
        '012': '',  # ضع الـ ID الفعلي لمجلد 012
        '015': ''   # ضع الـ ID الفعلي لمجلد 015
    }
    
    return folder_ids.get(folder_name, '')

def list_txt_files_in_folder(folder_id):
    """جلب جميع ملفات txt من مجلد"""
    files = []
    
    try:
        # رابط API لجلب الملفات
        url = f"https://www.googleapis.com/drive/v3/files?q='{folder_id}'+in+parents&fields=files(id,name,mimeType)"
        
        # ملاحظة: قد تحتاج إلى API key
        # response = requests.get(url, headers={'Authorization': f'Bearer {TOKEN}'})
        
        # للتبسيط، سنستخدم بنية ثابتة (يمكن تعديلها يدوياً)
        # يمكنك إضافة أسماء الملفات يدوياً هنا
        
        # مثال للملفات في مجلد 010:
        if '010' in folder_id or 'Wgx' in folder_id:
            for i in range(2, 10):
                files.append({
                    'name': f'010{i}.txt',
                    'id': f'file_010{i}'
                })
        
    except Exception as e:
        print(f"خطأ: {e}")
    
    return files

def download_txt_file(file_id, file_name):
    """تحميل محتوى ملف txt"""
    try:
        # رابط مباشر للتحميل
        url = f"https://drive.google.com/uc?export=download&id={file_id}"
        response = requests.get(url)
        
        if response.status_code == 200:
            return response.text
        else:
            print(f"فشل تحميل {file_name}")
            return ""
    except Exception as e:
        print(f"خطأ في تحميل {file_name}: {e}")
        return ""

def parse_txt_data(content, prefix):
    """تحليل محتوى ملف txt واستخراج البيانات (phone, id, name)"""
    data = []
    lines = content.split('\n')
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
        
        # تنسيق متوقع: phone,id,name أو phone|id|name
        parts = re.split('[,|]', line)
        
        if len(parts) >= 3:
            phone = parts[0].strip()
            fid = parts[1].strip()
            name = parts[2].strip()
            
            # إضافة البادئة إذا لم تكن موجودة
            if phone and not phone.startswith(prefix):
                phone = prefix + phone
            
            data.append({
                'phone': phone,
                'id': fid,
                'name': name
            })
        elif len(parts) == 2:
            # احتمال: phone,id فقط
            data.append({
                'phone': parts[0].strip(),
                'id': parts[1].strip(),
                'name': ''
            })
    
    return data

# ============================================
# قاعدة البيانات الرئيسية
# ============================================
DATABASE = []  # سيتم ملؤها عند بدء التشغيل

def load_all_data():
    """تحميل جميع البيانات من جميع المجلدات والملفات"""
    global DATABASE
    all_data = []
    
    print("\n" + "="*50)
    print("📥 جاري تحميل البيانات من Google Drive...")
    print("="*50)
    
    # ملاحظة: بما أن Google Drive API يتطلب مصادقة
    # سنستخدم بيانات تجريبية للتوضيح
    
    # بيانات تجريبية من الصورة التي أرسلتها
    sample_data = [
        # مجلد 010
        {'phone': '01002258912', 'id': '100007319070330', 'name': 'ﱞﱞﱞﱞﱞ ﱞﱞﱞﱞﱞ'},
        {'phone': '01003389658', 'id': '100005342984321', 'name': 'ۦۦ عمرو أبو عمر'},
        {'phone': '01007264681', 'id': '100014797141860', 'name': 'ۦٰٰٰٰٰٰٰٰٰٰٰ ۦٰٰٰٰٰٰٰٰٰٰٰٰﮩ الہٰٰہٰٰجہٰٰہٰٰنہٰٰہٰٰتہٰٰہٰٰل تہٰٰہٰٰہٰٰہٰٰامر٭ﹾﹾ٭'},
        {'phone': '01000931075', 'id': '100015570126678', 'name': 'حماده وجمال بدوى'},
        
        # مجلد 011 (مثال)
        {'phone': '01102258912', 'id': '200007319070331', 'name': 'محمد احمد'},
        {'phone': '01103389658', 'id': '200005342984322', 'name': 'احمد علي'},
        
        # مجلد 012 (مثال)
        {'phone': '01202258912', 'id': '300007319070332', 'name': 'سارة محمود'},
        
        # مجلد 015 (مثال)
        {'phone': '01502258912', 'id': '400007319070333', 'name': 'محمود حسن'},
    ]
    
    all_data.extend(sample_data)
    
    print(f"✅ تم تحميل {len(all_data)} سجل")
    print("="*50)
    
    DATABASE = all_data
    return all_data

# ============================================
# دوال البحث
# ============================================

def search_by_phone(phone):
    """البحث برقم الهاتف"""
    clean = re.sub(r'[^\d]', '', phone)
    clean = re.sub(r'^(20|0)?', '', clean)
    
    for record in DATABASE:
        record_phone = re.sub(r'[^\d]', '', record['phone'])
        record_phone = re.sub(r'^(20|0)?', '', record_phone)
        if clean == record_phone:
            return record
    return None

def search_by_id(search_id):
    """البحث بالمعرف"""
    clean = search_id.strip()
    for record in DATABASE:
        if clean == record['id']:
            return record
    return None

def search_by_name(name):
    """البحث بالاسم"""
    clean = name.strip().lower()
    for record in DATABASE:
        if clean in record['name'].lower():
            return record
    return None

def search(query):
    """البحث في جميع الحقول"""
    result = search_by_phone(query)
    if result:
        return result
    
    result = search_by_id(query)
    if result:
        return result
    
    result = search_by_name(query)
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
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Tahoma', 'Segoe UI', Arial, sans-serif;
            background: linear-gradient(135deg, #1877f2 0%, #0e5a8a 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container { max-width: 800px; margin: 0 auto; }
        .header {
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 20px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .header h1 { color: #1877f2; margin-bottom: 10px; }
        .subtitle { color: #666; font-size: 14px; }
        .search-card {
            background: white;
            border-radius: 20px;
            padding: 30px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .search-box { display: flex; gap: 10px; flex-wrap: wrap; }
        .search-box input {
            flex: 1;
            padding: 15px;
            font-size: 16px;
            border: 2px solid #ddd;
            border-radius: 10px;
            font-family: monospace;
            direction: ltr;
            text-align: left;
        }
        .search-box input:focus { outline: none; border-color: #1877f2; }
        .search-box button {
            padding: 15px 30px;
            background: #1877f2;
            color: white;
            border: none;
            border-radius: 10px;
            font-size: 16px;
            cursor: pointer;
            font-weight: bold;
        }
        .result-card {
            background: white;
            border-radius: 20px;
            padding: 30px;
            display: none;
            box-shadow: 0 10px 30px rgba(0,0,0,0.2);
        }
        .result-card.show { display: block; }
        .info-row { display: flex; margin-bottom: 15px; padding: 10px; background: #f5f5f5; border-radius: 10px; }
        .info-label { width: 100px; font-weight: bold; }
        .info-value { flex: 1; word-break: break-all; }
        .fb-link {
            display: inline-block;
            margin-top: 15px;
            padding: 10px 20px;
            background: #1877f2;
            color: white;
            text-decoration: none;
            border-radius: 8px;
        }
        .not-found { text-align: center; padding: 30px; color: #dc3545; }
        .loading { display: none; text-align: center; padding: 20px; }
        .loading.show { display: block; }
        .spinner {
            width: 40px;
            height: 40px;
            border: 4px solid #ddd;
            border-top: 4px solid #1877f2;
            border-radius: 50%;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }
        @keyframes spin { 0% { transform: rotate(0deg); } 100% { transform: rotate(360deg); } }
        .stats { text-align: center; font-size: 12px; color: rgba(255,255,255,0.7); margin-top: 20px; }
        .search-tips {
            background: #e3f2fd;
            border-radius: 10px;
            padding: 15px;
            margin-top: 20px;
            font-size: 13px;
            color: #1565c0;
        }
        .search-tips ul { margin-right: 20px; margin-top: 10px; }
        @media (max-width: 600px) { .search-box { flex-direction: column; } .info-row { flex-direction: column; } .info-label { width: 100%; margin-bottom: 5px; } }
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
                <input type="text" id="searchInput" placeholder="مثال: 01002258912 أو 100007319070330 أو محمد" autocomplete="off">
                <button onclick="search()">🔎 بحث</button>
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
            <div id="resultContent"></div>
        </div>
        
        <div class="stats">📊 قاعدة البيانات تحتوي على {{ db_count }} سجل</div>
    </div>
    
    <script>
        async function search() {
            const query = document.getElementById('searchInput').value.trim();
            if (!query) { alert('الرجاء إدخال رقم الهاتف أو المعرف أو الاسم'); return; }
            
            document.getElementById('searchBtn')?.setAttribute('disabled', 'disabled');
            document.getElementById('loading').classList.add('show');
            document.getElementById('resultCard').classList.remove('show');
            
            try {
                const response = await fetch('/search', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ query: query })
                });
                const result = await response.json();
                displayResult(result);
            } catch (error) {
                showError('حدث خطأ في الاتصال بالخادم');
            } finally {
                document.getElementById('searchBtn')?.removeAttribute('disabled');
                document.getElementById('loading').classList.remove('show');
            }
        }
        
        function displayResult(result) {
            const content = document.getElementById('resultContent');
            if (result.found) {
                content.innerHTML = `
                    <div class="info-row"><div class="info-label">👤 الاسم:</div><div class="info-value">${escapeHtml(result.name)}</div></div>
                    <div class="info-row"><div class="info-label">📱 رقم الهاتف:</div><div class="info-value">${escapeHtml(result.phone)}</div></div>
                    <div class="info-row"><div class="info-label">🆔 المعرف:</div><div class="info-value">${escapeHtml(result.id)}</div></div>
                    <div class="info-row"><div class="info-label">🔗 رابط الملف:</div><div class="info-value"><a href="https://www.facebook.com/${escapeHtml(result.id)}" target="_blank" class="fb-link">عرض حساب فيسبوك</a></div></div>
                `;
            } else {
                content.innerHTML = `<div class="not-found">❌ لم يتم العثور على: "${escapeHtml(result.query)}"</div>`;
            }
            document.getElementById('resultCard').classList.add('show');
        }
        
        function showError(msg) {
            document.getElementById('resultContent').innerHTML = `<div class="not-found">⚠️ ${msg}</div>`;
            document.getElementById('resultCard').classList.add('show');
        }
        
        function escapeHtml(text) { return text.replace(/[&<>]/g, function(m) { if (m === '&') return '&amp;'; if (m === '<') return '&lt;'; if (m === '>') return '&gt;'; return m; }); }
        
        document.getElementById('searchInput').addEventListener('keypress', function(e) { if (e.key === 'Enter') search(); });
    </script>
</body>
</html>
'''

# ============================================
# تحميل البيانات عند بدء التشغيل
# ============================================
print("\n🚀 بدء تشغيل خادم البحث...")
load_all_data()

# ============================================
# Routes
# ============================================

@app.route('/')
def home():
    return render_template_string(HTML_TEMPLATE, db_count=len(DATABASE))

@app.route('/search', methods=['POST'])
def search_api():
    data = request.get_json()
    query = data.get('query', '').strip()
    
    if not query:
        return jsonify({'found': False, 'error': 'No query provided'})
    
    result = search(query)
    
    if result:
        return jsonify({
            'found': True,
            'name': result['name'],
            'phone': result['phone'],
            'id': result['id'],
            'query': query
        })
    else:
        return jsonify({'found': False, 'query': query})

# ============================================
# التشغيل
# ============================================
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port, debug=False)

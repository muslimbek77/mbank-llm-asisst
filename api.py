"""
FastAPI Web Interface for Bank Data Analyst Assistant
Provides REST API endpoints for natural language to SQL conversion and Excel export
"""

from fastapi import FastAPI, HTTPException, Form
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import os
import json
from datetime import datetime
import uuid

from sql_generator import SQLGenerator
from query_executor import QueryExecutor
from excel_exporter import ExcelExporter

# Initialize FastAPI app
app = FastAPI(
    title="Bank Data Analyst API",
    description="AI-powered Data Analyst Assistant for bank systems - converts natural language to SQL and exports Excel reports",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add CORS middleware to allow frontend connections
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
sql_generator = SQLGenerator()
query_executor = QueryExecutor()
excel_exporter = ExcelExporter()

# Pydantic models for request/response
class QueryRequest(BaseModel):
    query: str
    output_filename: Optional[str] = None

class QueryResponse(BaseModel):
    success: bool
    message: str
    sql_query: Optional[str] = None
    row_count: Optional[int] = None
    column_count: Optional[int] = None
    excel_filename: Optional[str] = None
    download_url: Optional[str] = None

class SchemaResponse(BaseModel):
    schema_info: str
    database_stats: dict

class DatabaseStats(BaseModel):
    clients: int
    accounts: int
    transactions: int

@app.get("/", response_class=HTMLResponse)
async def home():
    """Bilingual web interface with dark mode for testing the API"""
    html_content = """
    <!DOCTYPE html>
    <html lang="uz">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title data-uz="Bank Ma'lumotlari Yordamchisi" data-en="Bank Data Analyst Assistant">Bank Ma'lumotlari Yordamchisi</title>
        <style>
            * {
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }
            
            body { 
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Roboto', sans-serif;
                background: #0d1117;
                color: #e6edf3;
                min-height: 100vh;
                line-height: 1.6;
            }
            
            .header {
                display: flex;
                justify-content: space-between;
                align-items: center;
                padding: 1rem 2rem;
                border-bottom: 1px solid #21262d;
                background: #161b22;
            }
            
            .logo {
                display: flex;
                align-items: center;
                gap: 0.5rem;
                font-size: 1.2rem;
                font-weight: 600;
                color: #58a6ff;
            }
            
            .lang-switcher {
                display: flex;
                gap: 0.5rem;
                background: #21262d;
                padding: 0.25rem;
                border-radius: 6px;
            }
            
            .lang-btn {
                padding: 0.5rem 1rem;
                background: transparent;
                border: none;
                color: #8b949e;
                cursor: pointer;
                border-radius: 4px;
                transition: all 0.2s;
                font-size: 0.875rem;
            }
            
            .lang-btn.active {
                background: #58a6ff;
                color: #0d1117;
            }
            
            .lang-btn:hover:not(.active) {
                background: #30363d;
                color: #e6edf3;
            }
            
            .container { 
                max-width: 900px;
                margin: 0 auto;
                padding: 2rem;
            }
            
            .title {
                text-align: center;
                font-size: 2rem;
                font-weight: 700;
                margin-bottom: 0.5rem;
                background: linear-gradient(135deg, #58a6ff, #7c3aed);
                -webkit-background-clip: text;
                -webkit-text-fill-color: transparent;
                background-clip: text;
            }
            
            .subtitle {
                text-align: center;
                color: #8b949e;
                margin-bottom: 2rem;
                font-size: 1.1rem;
            }
            
            .stats {
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
                gap: 1rem;
                margin-bottom: 2rem;
            }
            
            .stat-card {
                background: #161b22;
                border: 1px solid #21262d;
                padding: 1.5rem;
                border-radius: 8px;
                text-align: center;
                transition: transform 0.2s;
            }
            
            .stat-card:hover {
                transform: translateY(-2px);
                border-color: #58a6ff;
            }
            
            .stat-number {
                font-size: 1.8rem;
                font-weight: 700;
                color: #58a6ff;
                display: block;
            }
            
            .stat-label {
                color: #8b949e;
                font-size: 0.875rem;
                margin-top: 0.25rem;
            }
            
            .examples {
                background: #161b22;
                border: 1px solid #21262d;
                padding: 1.5rem;
                border-radius: 8px;
                margin-bottom: 2rem;
            }
            
            .examples h3 {
                color: #e6edf3;
                margin-bottom: 1rem;
                font-size: 1.1rem;
            }
            
            .example-query {
                background: #0d1117;
                border: 1px solid #21262d;
                padding: 0.75rem;
                margin: 0.5rem 0;
                border-radius: 6px;
                cursor: pointer;
                transition: all 0.2s;
                font-size: 0.875rem;
            }
            
            .example-query:hover {
                border-color: #58a6ff;
                background: #161b22;
            }
            
            .form-section {
                background: #161b22;
                border: 1px solid #21262d;
                padding: 2rem;
                border-radius: 8px;
                margin-bottom: 2rem;
            }
            
            .form-group { 
                margin-bottom: 1.5rem; 
            }
            
            label { 
                display: block; 
                margin-bottom: 0.5rem; 
                font-weight: 600;
                color: #e6edf3;
                font-size: 0.875rem;
            }
            
            textarea, input { 
                width: 100%; 
                padding: 0.75rem; 
                background: #0d1117;
                border: 1px solid #21262d; 
                border-radius: 6px; 
                font-size: 0.875rem;
                color: #e6edf3;
                transition: border-color 0.2s;
            }
            
            textarea:focus, input:focus {
                outline: none;
                border-color: #58a6ff;
            }
            
            textarea {
                height: 80px;
                resize: vertical;
                font-family: inherit;
            }
            
            .btn-primary { 
                background: #238636;
                color: white; 
                padding: 0.75rem 1.5rem; 
                border: none; 
                border-radius: 6px; 
                cursor: pointer; 
                font-size: 0.875rem;
                font-weight: 600;
                width: 100%;
                transition: all 0.2s;
            }
            
            .btn-primary:hover { 
                background: #2ea043;
                transform: translateY(-1px);
            }
            
            .btn-primary:active {
                transform: translateY(0);
            }
            
            .result { 
                margin-top: 1.5rem; 
                padding: 1rem; 
                border-radius: 6px; 
                display: none;
                border: 1px solid;
            }
            
            .success { 
                background: #0f2419; 
                border-color: #2ea043; 
                color: #4ac26b;
            }
            
            .error { 
                background: #2c0e0e; 
                border-color: #da3633; 
                color: #ff7b72;
            }
            
            .loading {
                text-align: center;
                color: #58a6ff;
                display: none;
                padding: 1rem;
            }
            
            .download-link {
                display: inline-flex;
                align-items: center;
                gap: 0.5rem;
                background: #238636;
                color: white;
                padding: 0.5rem 1rem;
                text-decoration: none;
                border-radius: 6px;
                margin-top: 1rem;
                font-size: 0.875rem;
                transition: background 0.2s;
            }
            
            .download-link:hover {
                background: #2ea043;
                color: white;
                text-decoration: none;
            }
            
            pre {
                background: #0d1117;
                border: 1px solid #21262d;
                padding: 1rem;
                border-radius: 6px;
                overflow-x: auto;
                font-size: 0.75rem;
                margin: 0.5rem 0;
                color: #e6edf3;
            }
            
            .hidden {
                display: none !important;
            }
        </style>
    </head>
    <body>
        <div class="header">
            <div class="logo">
                <span>🏦</span>
                <span data-uz="Bank Ma'lumotlari Yordamchisi" data-en="Bank Data Analyst">Bank Ma'lumotlari Yordamchisi</span>
            </div>
            <div class="lang-switcher">
                <button class="lang-btn active" onclick="setLanguage('uz', this)">O'zbekcha</button>
                <button class="lang-btn" onclick="setLanguage('en', this)">English</button>
            </div>
        </div>

        <div class="container">
            <h1 class="title" data-uz="Sun'iy Intellekt Tahlil Yordamchisi" data-en="AI Data Analyst Assistant">Sun'iy Intellekt Tahlil Yordamchisi</h1>
            <p class="subtitle" data-uz="Oddiy tildan SQL so'rovlar va Excel hisobotlar yaratish" data-en="From natural language to SQL queries and Excel reports">Oddiy tildan SQL so'rovlar va Excel hisobotlar yaratish</p>
            
            <div class="stats" id="stats">
                <!-- Database stats will be loaded here -->
            </div>
            
            <div class="examples">
                <h3 data-uz="📝 So'rov namunalari" data-en="📝 Example Queries">📝 So'rov namunalari</h3>
                <div class="uzbek-examples">
                    <div class="example-query" onclick="setQuery(this.innerText)">
                        2024 yil iyun oyida Toshkent viloyati bo'yicha jami tranzaksiyalar summasini ko'rsat
                    </div>
                    <div class="example-query" onclick="setQuery(this.innerText)">
                        Eng ko'p mijozlarga ega viloyatlar statistikasini ko'rsat
                    </div>
                    <div class="example-query" onclick="setQuery(this.innerText)">
                        Andijon viloyati bo'yicha hisoblar statistikasi
                    </div>
                </div>
                <div class="english-examples hidden">
                    <div class="example-query" onclick="setQuery(this.innerText)">
                        Show total transaction amount for June 2024 in Tashkent region
                    </div>
                    <div class="example-query" onclick="setQuery(this.innerText)">
                        Display statistics for regions with most clients
                    </div>
                    <div class="example-query" onclick="setQuery(this.innerText)">
                        Account statistics for Andijan region
                    </div>
                </div>
            </div>
            
            <div class="form-section">
                <form id="queryForm">
                    <div class="form-group">
                        <label for="query" data-uz="So'rovingizni oddiy tilda yozing:" data-en="Natural Language Query (Uzbek/English):">So'rovingizni oddiy tilda yozing:</label>
                        <textarea id="query" name="query" 
                            data-uz-placeholder="Masalan: '2024 yil iyun oyida Toshkent viloyati bo'yicha barcha tranzaksiyalar'"
                            data-en-placeholder="Enter your question, e.g., 'Show total transactions for June 2024 in Tashkent region'"
                            placeholder="Masalan: '2024 yil iyun oyida Toshkent viloyati bo'yicha barcha tranzaksiyalar'"></textarea>
                    </div>
                    
                    <div class="form-group">
                        <label for="filename" data-uz="Fayl nomi (majburiy emas):" data-en="Output Filename (optional):">Fayl nomi (majburiy emas):</label>
                        <input type="text" id="filename" name="filename" 
                            data-uz-placeholder="Avtomatik nom qo'yiladi"
                            data-en-placeholder="Auto-generated if empty"
                            placeholder="Avtomatik nom beriladi">
                    </div>
                    
                    <button type="submit" class="btn-primary">
                        <span data-uz="🔍 Tahlil qilish va hisobot yaratish" data-en="🔍 Analyze & Generate Excel Report">🔍 Tahlil qilish va hisobot yaratish</span>
                    </button>
                </form>
                
                <div class="loading" id="loading">
                    <p data-uz="⏳ So'rovingiz tahlil qilinmoqda... Biroz kutib turing." data-en="⏳ Processing your query... This may take a few seconds.">⏳ So'rovingiz tahlil qilinmoqda... Biroz kutib turing.</p>
                </div>
                
                <div class="result" id="result">
                    <!-- Results will appear here -->
                </div>
            </div>
        </div>

        <script>
            let currentLang = 'uz';
            
            // Define functions immediately to ensure they're available
            window.setQuery = function(text) {
                try {
                    const textarea = document.getElementById('query');
                    if (textarea) {
                        textarea.value = (text || '').trim();
                        textarea.focus();
                    }
                } catch (e) {
                    console.log('Error in setQuery:', e);
                }
            };
            
            window.setLanguage = function(lang, btnElement) {
                try {
                    currentLang = lang;
                    
                    // Update active button
                    document.querySelectorAll('.lang-btn').forEach(btn => btn.classList.remove('active'));
                    if (btnElement) btnElement.classList.add('active');
                    
                    // Update all translatable elements
                    document.querySelectorAll('[data-uz]').forEach(element => {
                        if (element.tagName === 'INPUT' || element.tagName === 'TEXTAREA') {
                            element.placeholder = element.getAttribute(`data-${lang}-placeholder`) || element.getAttribute(`data-${lang}`);
                        } else {
                            element.textContent = element.getAttribute(`data-${lang}`);
                        }
                    });
                    
                    // Show/hide language-specific examples
                    const uzbekExamples = document.querySelector('.uzbek-examples');
                    const englishExamples = document.querySelector('.english-examples');
                    if (lang === 'uz') {
                        if (uzbekExamples) uzbekExamples.classList.remove('hidden');
                        if (englishExamples) englishExamples.classList.add('hidden');
                    } else {
                        if (uzbekExamples) uzbekExamples.classList.add('hidden');
                        if (englishExamples) englishExamples.classList.remove('hidden');
                    }
                    
                    // Update page title
                    const titleEl = document.querySelector('.title');
                    if (titleEl) document.title = titleEl.getAttribute(`data-${lang}`);
                } catch (e) {
                    console.log('Error in setLanguage:', e);
                }
            };
            

            // Load database stats on page load
            fetch('/stats')
                .then(response => response.json())
                .then(data => {
                    document.getElementById('stats').innerHTML = `
                        <div class="stat-card">
                            <span class="stat-number">${data.clients.toLocaleString()}</span>
                            <span class="stat-label" data-uz="Mijozlar soni" data-en="Clients">Mijozlar soni</span>
                        </div>
                        <div class="stat-card">
                            <span class="stat-number">${data.accounts.toLocaleString()}</span>
                            <span class="stat-label" data-uz="Hisoblar soni" data-en="Accounts">Hisoblar soni</span>
                        </div>
                        <div class="stat-card">
                            <span class="stat-number">${data.transactions.toLocaleString()}</span>
                            <span class="stat-label" data-uz="Tranzaksiyalar soni" data-en="Transactions">Tranzaksiyalar soni</span>
                        </div>
                    `;
                    
                    // Apply current language to new elements
                    document.querySelectorAll('[data-uz]').forEach(element => {
                        if (element.getAttribute(`data-${currentLang}`)) {
                            element.textContent = element.getAttribute(`data-${currentLang}`);
                        }
                    });
                });


            document.getElementById('queryForm').addEventListener('submit', async function(e) {
                e.preventDefault();
                
                const query = document.getElementById('query').value;
                const filename = document.getElementById('filename').value;
                
                if (!query.trim()) {
                    showResult(
                        currentLang === 'uz' ? "Iltimos, savol yozing" : 'Please enter a query', 
                        'error'
                    );
                    return;
                }
                
                // Show loading
                document.getElementById('loading').style.display = 'block';
                document.getElementById('result').style.display = 'none';
                
                try {
                    const formData = new FormData();
                    formData.append('query', query);
                    if (filename) formData.append('output_filename', filename);
                    
                    const response = await fetch('/query', {
                        method: 'POST',
                        body: formData
                    });
                    
                    const data = await response.json();
                    
                    document.getElementById('loading').style.display = 'none';
                    
                    if (data.success) {
                        const successMsg = currentLang === 'uz' 
                            ? `<h3>✅ So'rov muvaffaqiyatli bajarildi!</h3>
                               <p><strong>Hosil bo'lgan SQL:</strong></p>
                               <pre>${data.sql_query}</pre>
                               <p><strong>Natijalar:</strong> ${data.row_count} qator, ${data.column_count} ustun</p>
                               <p><strong>Excel fayli:</strong> ${data.excel_filename}</p>
                               <a href="${data.download_url}" class="download-link">
                                   📥 Excel hisobotni yuklab olish
                               </a>`
                            : `<h3>✅ Query Processed Successfully!</h3>
                               <p><strong>Generated SQL:</strong></p>
                               <pre>${data.sql_query}</pre>
                               <p><strong>Results:</strong> ${data.row_count} rows, ${data.column_count} columns</p>
                               <p><strong>Excel File:</strong> ${data.excel_filename}</p>
                               <a href="${data.download_url}" class="download-link">
                                   📥 Download Excel Report
                               </a>`;
                        showResult(successMsg, 'success');
                    } else {
                        const errorMsg = currentLang === 'uz' 
                            ? `❌ Xato: ${data.message}` 
                            : `❌ Error: ${data.message}`;
                        showResult(errorMsg, 'error');
                    }
                } catch (error) {
                    document.getElementById('loading').style.display = 'none';
                    const networkError = currentLang === 'uz' 
                        ? `❌ Tarmoq xatosi: ${error.message}` 
                        : `❌ Network Error: ${error.message}`;
                    showResult(networkError, 'error');
                }
            });
            
            function showResult(message, type) {
                const resultDiv = document.getElementById('result');
                resultDiv.innerHTML = message;
                resultDiv.className = `result ${type}`;
                resultDiv.style.display = 'block';
            }
        </script>
    </body>
    </html>
    """
    return html_content

@app.post("/query", response_model=QueryResponse)
async def process_query(
    query: str = Form(...),
    output_filename: Optional[str] = Form(None)
):
    """
    Process natural language query and generate Excel report
    
    Args:
        query: Natural language question in Uzbek or English
        output_filename: Optional custom filename for Excel output
    
    Returns:
        QueryResponse with success status, SQL query, and download information
    """
    try:
        if not query.strip():
            raise HTTPException(status_code=400, detail="Query cannot be empty")
        
        # Generate SQL from natural language
        sql_query = sql_generator.generate_sql(query.strip())
        if not sql_query:
            raise HTTPException(status_code=400, detail="Could not generate SQL query from natural language input")
        
        # Execute SQL query
        success, data, error = query_executor.execute_query(sql_query)
        if not success:
            raise HTTPException(status_code=500, detail=f"Query execution failed: {error}")
        
        if data is None or data.empty:
            return QueryResponse(
                success=True,
                message="Query executed successfully but returned no results",
                sql_query=sql_query.strip(),
                row_count=0,
                column_count=0
            )
        
        # Generate unique filename if not provided
        if not output_filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            random_id = str(uuid.uuid4())[:8]
            output_filename = f"bank_analysis_{timestamp}_{random_id}.xlsx"
        
        # Export to Excel
        excel_path = excel_exporter.export_to_excel(data, query, output_filename)
        
        # Create download URL
        download_url = f"/download/{os.path.basename(excel_path)}"
        
        return QueryResponse(
            success=True,
            message=f"Query processed successfully! Generated {len(data)} rows with {len(data.columns)} columns",
            sql_query=sql_query.strip(),
            row_count=len(data),
            column_count=len(data.columns),
            excel_filename=os.path.basename(excel_path),
            download_url=download_url
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.get("/schema", response_model=SchemaResponse)
async def get_schema():
    """Get database schema information and statistics"""
    try:
        schema_info = sql_generator.get_schema_info()
        database_stats = query_executor.get_table_stats()
        
        return SchemaResponse(
            schema_info=schema_info,
            database_stats=database_stats
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving schema: {str(e)}")

@app.get("/stats", response_model=DatabaseStats)
async def get_database_stats():
    """Get current database statistics"""
    try:
        stats = query_executor.get_table_stats()
        return DatabaseStats(
            clients=stats.get('clients', 0),
            accounts=stats.get('accounts', 0),
            transactions=stats.get('transactions', 0)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving stats: {str(e)}")

@app.get("/download/{filename}")
async def download_file(filename: str):
    """Download generated Excel files"""
    try:
        file_path = os.path.join("outputs", filename)
        
        if not os.path.exists(file_path):
            raise HTTPException(status_code=404, detail="File not found")
        
        return FileResponse(
            path=file_path,
            filename=filename,
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error downloading file: {str(e)}")

@app.get("/files")
async def list_files():
    """List all generated Excel files"""
    try:
        files = []
        output_dir = "outputs"
        
        if os.path.exists(output_dir):
            for filename in os.listdir(output_dir):
                if filename.endswith('.xlsx'):
                    file_path = os.path.join(output_dir, filename)
                    stat = os.stat(file_path)
                    files.append({
                        "filename": filename,
                        "size": stat.st_size,
                        "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                        "download_url": f"/download/{filename}"
                    })
        
        # Sort by creation time, newest first
        files.sort(key=lambda x: x['created'], reverse=True)
        
        return {"files": files}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing files: {str(e)}")

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        # Test database connection
        stats = query_executor.get_table_stats()
        return {
            "status": "healthy",
            "database": "connected",
            "total_records": sum(stats.values()) if isinstance(list(stats.values())[0], int) else "unknown"
        }
    except Exception as e:
        return {
            "status": "unhealthy",
            "error": str(e)
        }

if __name__ == "__main__":
    import uvicorn
    
    # Create outputs directory if it doesn't exist
    os.makedirs("outputs", exist_ok=True)
    
    print("🏦 Starting Bank Data Analyst API Server...")
    print("📊 Database ready with 1.2M+ records")
    print("🔍 Natural Language to SQL conversion enabled")
    print("📈 Excel export with charts enabled")
    print("🌐 Web interface available at http://0.0.0.0:5000")
    print("📚 API documentation at http://0.0.0.0:5000/docs")
    
    uvicorn.run(app, host="0.0.0.0", port=5000)
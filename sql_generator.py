import re
import json
from typing import Dict, List, Optional
from models import Client, Account, Transaction

class SQLGenerator:
    def __init__(self):
        self.schema_context = self._build_schema_context()
        self.query_patterns = self._load_query_patterns()
    
    def _build_schema_context(self) -> str:
        """Build database schema context for LLM"""
        schema = """
Database Schema for Bank System:

1. CLIENTS table:
   - id (INTEGER, PRIMARY KEY): Unique client identifier
   - name (STRING): Client's full name
   - birth_date (DATETIME): Client's date of birth
   - region (STRING): Client's region (e.g., 'Toshkent viloyati', 'Andijon', 'Buxoro', etc.)
   - created_at (DATETIME): When client record was created

2. ACCOUNTS table:
   - id (INTEGER, PRIMARY KEY): Unique account identifier  
   - client_id (INTEGER, FOREIGN KEY): References clients.id
   - balance (DECIMAL): Current account balance
   - open_date (DATETIME): When account was opened
   - account_type (STRING): Type of account ('checking', 'savings', 'credit')

3. TRANSACTIONS table:
   - id (INTEGER, PRIMARY KEY): Unique transaction identifier
   - account_id (INTEGER, FOREIGN KEY): References accounts.id
   - amount (DECIMAL): Transaction amount (positive for deposits, negative for withdrawals)
   - date (DATETIME): When transaction occurred
   - type (STRING): Transaction type ('deposit', 'withdrawal', 'transfer', 'payment')
   - description (TEXT): Transaction description

Relationships:
- One client can have multiple accounts (one-to-many)
- One account can have multiple transactions (one-to-many)
- To get client info for transactions: JOIN transactions -> accounts -> clients

Available regions in Uzbekistan:
Toshkent shahri, Toshkent viloyati, Andijon, Buxoro, Jizzax, Qashqadaryo, Navoi, 
Namangan, Samarqand, Surxondaryo, Sirdaryo, Farg'ona, Xorazm, Qoraqalpog'iston
        """
        return schema
    
    def _load_query_patterns(self) -> Dict:
        """Load comprehensive query patterns for natural language processing"""
        return {
            "sum_by_region_month": {
                "pattern": r"(?i)(jami|umumiy|sum|total).*tranzaksiya.*(sum|miqdor|amount).*(\d{4}).*(\w+).*(viloyat|region)",
                "template": """
SELECT 
    c.region,
    SUM(t.amount) as total_amount,
    COUNT(t.id) as transaction_count,
    AVG(t.amount) as average_transaction
FROM transactions t
JOIN accounts a ON t.account_id = a.id
JOIN clients c ON a.client_id = c.id
WHERE EXTRACT(YEAR FROM t.date) = {year}
    AND EXTRACT(MONTH FROM t.date) = {month}
    AND c.region LIKE '%{region}%'
GROUP BY c.region
ORDER BY total_amount DESC
                """
            },
            "clients_by_region": {
                "pattern": r"(?i)(mijoz|client).*(viloyat|region).*(statistik|statistic|ko'rsat|show)",
                "template": """
SELECT 
    c.region,
    COUNT(DISTINCT c.id) as client_count,
    COUNT(DISTINCT a.id) as account_count,
    AVG(a.balance) as avg_balance,
    SUM(a.balance) as total_balance
FROM clients c
LEFT JOIN accounts a ON c.id = a.client_id
GROUP BY c.region
ORDER BY client_count DESC
                """
            },
            "most_clients_by_region": {
                "pattern": r"(?i)(eng\s*ko'p|top|most).*(mijoz|client).*(viloyat|region)",
                "template": """
SELECT 
    c.region,
    COUNT(DISTINCT c.id) as client_count,
    COUNT(DISTINCT a.id) as account_count,
    AVG(a.balance) as avg_balance,
    SUM(a.balance) as total_balance
FROM clients c
LEFT JOIN accounts a ON c.id = a.client_id
GROUP BY c.region
ORDER BY client_count DESC
LIMIT 10
                """
            },
            "region_stats": {
                "pattern": r"(?i)(statistik|stats).*(\w+\s*viloyat)",
                "template": """
SELECT 
    c.region,
    COUNT(DISTINCT c.id) as client_count,
    COUNT(DISTINCT a.id) as account_count,
    COUNT(t.id) as transaction_count,
    AVG(a.balance) as avg_balance,
    SUM(t.amount) as total_transaction_amount
FROM clients c
LEFT JOIN accounts a ON c.id = a.client_id
LEFT JOIN transactions t ON a.id = t.account_id
WHERE c.region LIKE '%{region}%'
GROUP BY c.region
                """
            },
            "monthly_transactions": {
                "pattern": r"(?i)(\d{4}).*(\d{1,2}|\w+).*oy.*tranzaksiya",
                "template": """
SELECT 
    DATE_TRUNC('month', t.date) as month,
    COUNT(t.id) as transaction_count,
    SUM(CASE WHEN t.amount > 0 THEN t.amount ELSE 0 END) as total_deposits,
    SUM(CASE WHEN t.amount < 0 THEN ABS(t.amount) ELSE 0 END) as total_withdrawals,
    SUM(t.amount) as net_amount
FROM transactions t
WHERE EXTRACT(YEAR FROM t.date) = {year}
    AND EXTRACT(MONTH FROM t.date) = {month}
GROUP BY DATE_TRUNC('month', t.date)
ORDER BY month
                """
            },
            "top_clients": {
                "pattern": r"(?i)(eng\s*ko'p|top|best).*mijoz",
                "template": """
SELECT 
    c.name,
    c.region,
    COUNT(a.id) as account_count,
    SUM(a.balance) as total_balance,
    COUNT(t.id) as transaction_count
FROM clients c
JOIN accounts a ON c.id = a.client_id
LEFT JOIN transactions t ON a.id = t.account_id
GROUP BY c.id, c.name, c.region
ORDER BY total_balance DESC
LIMIT 50
                """
            },
            "account_types_stats": {
                "pattern": r"(?i)(hisob|account).*(tur|type|statistik|stats)",
                "template": """
SELECT 
    account_type,
    COUNT(*) as account_count,
    AVG(balance) as average_balance,
    SUM(balance) as total_balance,
    MIN(balance) as min_balance,
    MAX(balance) as max_balance
FROM accounts
GROUP BY account_type
ORDER BY total_balance DESC
                """
            },
            "balance_analysis": {
                "pattern": r"(?i)(balans|balance|qoldiq).*(tahlil|analysis|ko'rsat|show)",
                "template": """
SELECT 
    account_type,
    CASE 
        WHEN balance < 1000 THEN 'Low (< 1000)'
        WHEN balance < 10000 THEN 'Medium (1K-10K)'
        WHEN balance < 50000 THEN 'High (10K-50K)'
        ELSE 'Very High (50K+)'
    END as balance_range,
    COUNT(*) as account_count,
    AVG(balance) as avg_balance
FROM accounts
GROUP BY account_type, balance_range
ORDER BY account_type, avg_balance DESC
                """
            },
            "regional_summary": {
                "pattern": r"(?i)(viloyat|region).*(jami|total|umumiy|summary)",
                "template": """
SELECT 
    c.region,
    COUNT(DISTINCT c.id) as total_clients,
    COUNT(DISTINCT a.id) as total_accounts,
    ROUND(AVG(a.balance), 2) as avg_balance,
    ROUND(SUM(a.balance), 2) as total_balance,
    ROUND(AVG(EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM c.birth_date)), 1) as avg_age
FROM clients c
LEFT JOIN accounts a ON c.id = a.client_id
GROUP BY c.region
ORDER BY total_balance DESC
                """
            },
            "age_demographics": {
                "pattern": r"(?i)(yosh|age).*(statistik|demographic|tahlil|analysis)",
                "template": """
SELECT 
    CASE 
        WHEN EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM birth_date) < 25 THEN '18-24'
        WHEN EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM birth_date) < 35 THEN '25-34'
        WHEN EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM birth_date) < 45 THEN '35-44'
        WHEN EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM birth_date) < 55 THEN '45-54'
        WHEN EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM birth_date) < 65 THEN '55-64'
        ELSE '65+'
    END as age_group,
    COUNT(*) as client_count,
    ROUND(AVG(COALESCE(a.balance, 0)), 2) as avg_balance
FROM clients c
LEFT JOIN accounts a ON c.id = a.client_id
GROUP BY age_group
ORDER BY age_group
                """
            }
        }
    
    def _parse_month(self, month_str: str) -> int:
        """Convert month name to number"""
        month_map = {
            'yanvar': 1, 'january': 1, 'jan': 1,
            'fevral': 2, 'february': 2, 'feb': 2,
            'mart': 3, 'march': 3, 'mar': 3,
            'aprel': 4, 'april': 4, 'apr': 4,
            'may': 5, 'mai': 5,
            'iyun': 6, 'june': 6, 'jun': 6,
            'iyul': 7, 'july': 7, 'jul': 7,
            'avgust': 8, 'august': 8, 'aug': 8,
            'sentabr': 9, 'september': 9, 'sep': 9,
            'oktabr': 10, 'october': 10, 'oct': 10,
            'noyabr': 11, 'november': 11, 'nov': 11,
            'dekabr': 12, 'december': 12, 'dec': 12
        }
        
        month_str = month_str.lower().strip()
        if month_str.isdigit():
            return int(month_str)
        return month_map.get(month_str, 6)  # Default to June
    
    def _sanitize_region(self, region: str) -> str:
        """Sanitize region input to prevent SQL injection"""
        valid_regions = {
            'toshkent', 'andijon', 'buxoro', 'jizzax', 'qashqadaryo', 
            'navoi', 'namangan', 'samarqand', 'surxondaryo', 'sirdaryo', 
            'fargona', 'xorazm', 'qoraqalpogiston'
        }
        
        # Clean and validate region
        clean_region = region.lower().strip().replace("'", "")
        if clean_region in valid_regions:
            return clean_region
        return 'toshkent'  # Default safe value
    
    def generate_sql(self, natural_query: str) -> Optional[str]:
        """Generate SQL query from natural language input"""
        
        # Clean the input
        query = natural_query.lower().strip()
        
        # Try to match patterns
        for pattern_name, pattern_info in self.query_patterns.items():
            match = re.search(pattern_info["pattern"], query)
            if match:
                return self._format_template(pattern_name, match, query)
        
        # If no pattern matches, try to generate a simple query
        return self._generate_fallback_query(query)
    
    def _format_template(self, pattern_name: str, match, query: str) -> str:
        """Format SQL template with extracted parameters using safe parameterization"""
        template = self.query_patterns[pattern_name]["template"]
        
        if pattern_name == "sum_by_region_month":
            # Extract year, month, and region with validation
            year = re.search(r'\d{4}', query)
            # First try to match month names, then fallback to digits
            month_match = re.search(r'(yanvar|fevral|mart|aprel|may|iyun|iyul|avgust|sentabr|oktabr|noyabr|dekabr|january|february|march|april|may|june|july|august|september|october|november|december)', query)
            if not month_match:
                month_match = re.search(r'(\d{1,2})\s*(oy|oyida|month)', query)
            region_match = re.search(r'(toshkent|andijon|buxoro|jizzax|qashqadaryo|navoi|namangan|samarqand|surxondaryo|sirdaryo|farg\'ona|xorazm|qoraqalpog\'iston)', query)
            
            year_val = int(year.group()) if year else 2024
            month_val = self._parse_month(month_match.group()) if month_match else 6
            region_val = self._sanitize_region(region_match.group() if region_match else 'toshkent')
            
            # Use parameterized template for safety
            return template.format(year=year_val, month=month_val, region=region_val)
            
        elif pattern_name == "region_stats":
            region_match = re.search(r'(toshkent|andijon|buxoro|jizzax|qashqadaryo|navoi|namangan|samarqand|surxondaryo|sirdaryo|farg\'ona|xorazm|qoraqalpog\'iston)', query)
            region_val = self._sanitize_region(region_match.group() if region_match else 'toshkent')
            return template.format(region=region_val)
            
        elif pattern_name == "monthly_transactions":
            year = re.search(r'\d{4}', query)
            # First try to match month names, then fallback to digits
            month_match = re.search(r'(yanvar|fevral|mart|aprel|may|iyun|iyul|avgust|sentabr|oktabr|noyabr|dekabr|january|february|march|april|may|june|july|august|september|october|november|december)', query)
            if not month_match:
                month_match = re.search(r'(\d{1,2})\s*(oy|oyida|month)', query)
            
            year_val = int(year.group()) if year else 2024
            month_val = self._parse_month(month_match.group()) if month_match else 6
            
            return template.format(year=year_val, month=month_val)
        
        return template
    
    def _generate_fallback_query(self, query: str) -> str:
        """Generate a smart fallback query for general requests"""
        
        query_lower = query.lower()
        
        # Regional analysis
        if any(word in query_lower for word in ['viloyat', 'region', 'regional']):
            return """
SELECT 
    c.region,
    COUNT(DISTINCT c.id) as client_count,
    COUNT(DISTINCT a.id) as account_count,
    ROUND(AVG(a.balance), 2) as avg_balance,
    ROUND(SUM(a.balance), 2) as total_balance
FROM clients c
LEFT JOIN accounts a ON c.id = a.client_id
GROUP BY c.region
ORDER BY client_count DESC
            """
        
        # Client analysis
        elif any(word in query_lower for word in ['mijoz', 'client', 'customer']):
            return """
SELECT 
    c.name, 
    c.region, 
    COUNT(a.id) as account_count,
    ROUND(COALESCE(AVG(a.balance), 0), 2) as avg_balance,
    ROUND(COALESCE(SUM(a.balance), 0), 2) as total_balance
FROM clients c 
LEFT JOIN accounts a ON c.id = a.client_id 
GROUP BY c.id, c.name, c.region 
ORDER BY total_balance DESC 
LIMIT 100
            """
        
        # Account balance analysis
        elif any(word in query_lower for word in ['balans', 'balance', 'qoldiq', 'hisob']):
            return """
SELECT 
    a.account_type,
    COUNT(a.id) as account_count,
    ROUND(AVG(a.balance), 2) as average_balance,
    ROUND(MAX(a.balance), 2) as max_balance,
    ROUND(MIN(a.balance), 2) as min_balance,
    ROUND(SUM(a.balance), 2) as total_balance
FROM accounts a
GROUP BY a.account_type
ORDER BY total_balance DESC
            """
        
        # Transaction analysis
        elif any(word in query_lower for word in ['tranzaksiya', 'transaction', 'pul', 'money']):
            return """
SELECT 
    t.type as transaction_type,
    COUNT(t.id) as transaction_count,
    ROUND(SUM(t.amount), 2) as total_amount,
    ROUND(AVG(t.amount), 2) as average_amount,
    DATE_TRUNC('month', t.date) as month
FROM transactions t
WHERE t.date >= CURRENT_DATE - INTERVAL '12 months'
GROUP BY t.type, DATE_TRUNC('month', t.date)
ORDER BY month DESC, total_amount DESC
LIMIT 50
            """
        
        # Age demographics 
        elif any(word in query_lower for word in ['yosh', 'age', 'demographic']):
            return """
SELECT 
    CASE 
        WHEN EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM birth_date) < 25 THEN '18-24'
        WHEN EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM birth_date) < 35 THEN '25-34'
        WHEN EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM birth_date) < 45 THEN '35-44'
        WHEN EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM birth_date) < 55 THEN '45-54'
        WHEN EXTRACT(YEAR FROM CURRENT_DATE) - EXTRACT(YEAR FROM birth_date) < 65 THEN '55-64'
        ELSE '65+'
    END as age_group,
    COUNT(*) as client_count,
    ROUND(AVG(COALESCE(total_balance, 0)), 2) as avg_balance_per_client
FROM clients c
LEFT JOIN (
    SELECT client_id, SUM(balance) as total_balance 
    FROM accounts 
    GROUP BY client_id
) a ON c.id = a.client_id
GROUP BY age_group
ORDER BY 
    CASE age_group
        WHEN '18-24' THEN 1
        WHEN '25-34' THEN 2  
        WHEN '35-44' THEN 3
        WHEN '45-54' THEN 4
        WHEN '55-64' THEN 5
        ELSE 6
    END
            """
        
        # Statistics and summary 
        elif any(word in query_lower for word in ['statistik', 'statistics', 'summary', 'jami', 'total', 'umumiy']):
            return """
SELECT 
    'System Overview' as metric_category,
    'Total Clients' as metric_name,
    (SELECT COUNT(*) FROM clients) as metric_value,
    'clients' as unit
UNION ALL
SELECT 
    'System Overview',
    'Total Accounts', 
    (SELECT COUNT(*) FROM accounts),
    'accounts'
UNION ALL
SELECT 
    'System Overview',
    'Total Transactions',
    (SELECT COUNT(*) FROM transactions),
    'transactions'
UNION ALL  
SELECT 
    'Financial Overview',
    'Total Account Balance',
    (SELECT ROUND(SUM(balance), 2) FROM accounts),
    'currency_units'
UNION ALL
SELECT 
    'Financial Overview', 
    'Average Account Balance',
    (SELECT ROUND(AVG(balance), 2) FROM accounts),
    'currency_units'
ORDER BY metric_category, metric_name
            """
        
        # Default comprehensive overview
        return """
SELECT 
    'Database Overview' as section,
    'Total Records' as metric,
    ((SELECT COUNT(*) FROM clients) + 
     (SELECT COUNT(*) FROM accounts) + 
     (SELECT COUNT(*) FROM transactions)) as value,
    'records' as unit
UNION ALL
SELECT 
    'Client Analytics',
    'Total Clients',
    (SELECT COUNT(*) FROM clients),
    'clients'
UNION ALL
SELECT 
    'Account Analytics', 
    'Total Accounts',
    (SELECT COUNT(*) FROM accounts),
    'accounts'
UNION ALL
SELECT 
    'Financial Analytics',
    'Total Balance',
    (SELECT ROUND(SUM(balance), 2) FROM accounts),
    'currency'
ORDER BY section, metric
        """

    def get_schema_info(self) -> str:
        """Return database schema information"""
        return self.schema_context
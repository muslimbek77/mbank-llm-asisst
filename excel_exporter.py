import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, PieChart, LineChart, Reference
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils.dataframe import dataframe_to_rows
from datetime import datetime
import os
from typing import Dict, Any, Optional

class ExcelExporter:
    def __init__(self, output_dir: str = "outputs"):
        self.output_dir = output_dir
        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
        
        # Language-specific labels
        self.labels = {
            'uz': {
                'report_title': "Bank Ma'lumotlar Tahlili Hisoboti",
                'generated': "Yaratildi",
                'query': "So'rov",
                'query_results': "So'rov Natijalari", 
                'charts_visualizations': "Diagrammalar va Tasvirlar",
                'summary_insights': "Xulosa va Tahlillar",
                'query_analysis': "So'rov Tahlili:",
                'original_query': "• Asl so'rov:",
                'execution_time': "• Bajarilish vaqti:",
                'data_statistics': "Ma'lumotlar Statistikasi:",
                'total_rows': "• Jami qatorlar:",
                'total_columns': "• Jami ustunlar:",
                'columns': "• Ustunlar:",
                'numeric_insights': "Raqamli Ko'rsatkichlar:",
                'average': "O'rtacha",
                'maximum': "Maksimal",
                'minimum': "Minimal", 
                'total': "Jami",
                'charts_description': "Diagrammalar ma'lumotlar tuzilishi va so'rov natijalariga asoslanib yaratilgan",
                'category': "Kategoriya",
                'value': "Qiymat",
                'distribution': "Taqsimot"
            },
            'en': {
                'report_title': "Bank Data Analysis Report",
                'generated': "Generated",
                'query': "Query",
                'query_results': "Query Results",
                'charts_visualizations': "Charts & Visualizations", 
                'summary_insights': "Summary & Insights",
                'query_analysis': "Query Analysis:",
                'original_query': "• Original Query:",
                'execution_time': "• Execution Time:",
                'data_statistics': "Data Statistics:",
                'total_rows': "• Total Rows:",
                'total_columns': "• Total Columns:",
                'columns': "• Columns:",
                'numeric_insights': "Numeric Insights:",
                'average': "Average",
                'maximum': "Maximum", 
                'minimum': "Minimum",
                'total': "Total",
                'charts_description': "Charts are generated based on your data structure and query results",
                'category': "Category",
                'value': "Value",
                'distribution': "Distribution"
            }
        }
    
    def detect_language(self, query: str) -> str:
        """Detect query language (Uzbek or English)"""
        # Common Uzbek words/patterns
        uzbek_indicators = [
            'yil', 'oyida', 'bo\'yicha', 'viloyat', 'jami', 'tranzaksiya', 
            'ko\'rsat', 'statistik', 'mijoz', 'hisob', 'so\'rov',
            'umumiy', 'eng', 'yuqori', 'past', 'qancha', 'nechta'
        ]
        
        # Common English words/patterns  
        english_indicators = [
            'show', 'total', 'transaction', 'client', 'account', 'region',
            'statistics', 'analysis', 'report', 'sum', 'count', 'by',
            'highest', 'lowest', 'average', 'maximum', 'minimum'
        ]
        
        query_lower = query.lower()
        uzbek_score = sum(1 for word in uzbek_indicators if word in query_lower)
        english_score = sum(1 for word in english_indicators if word in query_lower)
        
        # Return detected language, default to Uzbek if unclear
        return 'en' if english_score > uzbek_score else 'uz'
    
    def _sanitize_filename(self, filename: str) -> str:
        """Sanitize filename to prevent security issues"""
        import re
        
        # Remove directory separators and path components
        filename = os.path.basename(filename)
        
        # Allow only safe characters: letters, numbers, dots, underscores, hyphens
        filename = re.sub(r'[^a-zA-Z0-9._-]', '_', filename)
        
        # Truncate to reasonable length
        if len(filename) > 100:
            # Keep extension if present
            name_part = filename[:90]
            if '.' in filename:
                ext_part = filename[filename.rfind('.'):]
                filename = name_part + ext_part
            else:
                filename = name_part
        
        # Ensure filename is not empty or dangerous
        if not filename or filename.startswith('.') or len(filename) < 1:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"bank_analysis_{timestamp}"
            
        return filename
    
    def export_to_excel(self, data: pd.DataFrame, query: str, filename: Optional[str] = None, language: Optional[str] = None) -> str:
        """
        Export DataFrame to Excel with charts and formatting
        
        Args:
            data: DataFrame containing query results
            query: Original natural language query for context
            filename: Optional custom filename
            language: Optional language code ('uz' or 'en'), auto-detected if None
            
        Returns:
            Path to generated Excel file
        """
        # Auto-detect language if not specified
        if language is None:
            language = self.detect_language(query)
        
        # Handle filename and ensure .xlsx extension with security sanitization
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"bank_analysis_{timestamp}.xlsx"
        else:
            # Security: Sanitize filename to prevent path traversal attacks
            filename = self._sanitize_filename(filename)
            if not filename.lower().endswith('.xlsx'):
                filename += '.xlsx'
        
        filepath = os.path.join(self.output_dir, filename)
        
        # Security: Ensure file is written within the outputs directory
        real_filepath = os.path.realpath(filepath)
        real_output_dir = os.path.realpath(self.output_dir)
        if not real_filepath.startswith(real_output_dir):
            # If path escapes outputs directory, use auto-generated safe name
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"bank_analysis_{timestamp}.xlsx"
            filepath = os.path.join(self.output_dir, filename)
        
        # Create workbook
        wb = Workbook()
        
        # Remove default sheet and create our sheets
        if wb.active:
            wb.remove(wb.active)
        
        # 1. Main data sheet
        self._create_data_sheet(wb, data, query, language)
        
        # 2. Charts sheet
        self._create_charts_sheet(wb, data, language)
        
        # 3. Summary sheet
        self._create_summary_sheet(wb, data, query, language)
        
        # Save workbook
        wb.save(filepath)
        
        return filepath
    
    def _create_data_sheet(self, wb: Workbook, data: pd.DataFrame, query: str, language: str = 'uz'):
        """Create main data sheet with formatted results"""
        labels = self.labels[language]
        ws = wb.create_sheet(labels['query_results'])
        
        # Add header information
        ws['A1'] = labels['report_title']
        ws['A1'].font = Font(size=16, bold=True)
        ws['A2'] = f"{labels['generated']}: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        ws['A3'] = f"{labels['query']}: {query[:100]}..." if len(query) > 100 else f"{labels['query']}: {query}"
        ws['A3'].font = Font(italic=True)
        
        # Add data starting from row 5
        start_row = 5
        
        # Add column headers with formatting
        for col_idx, column in enumerate(data.columns, 1):
            cell = ws.cell(row=start_row, column=col_idx, value=column)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            cell.alignment = Alignment(horizontal="center")
        
        # Add data rows
        for row_idx, row in enumerate(data.itertuples(index=False), start_row + 1):
            for col_idx, value in enumerate(row, 1):
                cell = ws.cell(row=row_idx, column=col_idx, value=value)
                
                # Format numeric values
                if isinstance(value, (int, float)):
                    if abs(value) > 1000:
                        cell.number_format = '#,##0.00'
                    else:
                        cell.number_format = '0.00'
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
    
    def _create_charts_sheet(self, wb: Workbook, data: pd.DataFrame, language: str = 'uz'):
        """Create charts based on data characteristics"""
        labels = self.labels[language]
        ws = wb.create_sheet(labels['charts_visualizations'])
        
        # Sheet title
        ws['A1'] = labels['charts_visualizations']
        ws['A1'].font = Font(size=16, bold=True)
        
        # Try to create appropriate charts based on data
        if len(data.columns) >= 2:
            chart_row = 3
            
            # Try to find numeric columns for charts
            numeric_columns = data.select_dtypes(include=['int64', 'float64']).columns
            categorical_columns = data.select_dtypes(include=['object']).columns
            
            if len(numeric_columns) >= 1 and len(categorical_columns) >= 1:
                # Create bar chart
                bar_chart_row = self._create_bar_chart(ws, data, chart_row, language)
                chart_row = bar_chart_row + 20
                
                # Create pie chart if appropriate
                if len(data) <= 20:  # Only for small datasets
                    pie_chart_row = self._create_pie_chart(ws, data, chart_row, language)
                    chart_row = pie_chart_row + 20
            
            # Add chart descriptions
            ws['A2'] = labels['charts_description']
            ws['A2'].font = Font(italic=True)
    
    def _create_bar_chart(self, ws, data: pd.DataFrame, start_row: int, language: str = 'uz') -> int:
        """Create a bar chart from data"""
        try:
            # Find best columns for chart
            numeric_col = data.select_dtypes(include=['int64', 'float64']).columns[0]
            categorical_col = data.select_dtypes(include=['object']).columns[0]
            
            # Prepare data (take top 10 rows to avoid overcrowding)
            chart_data = data.head(10)
            
            # Add data for chart
            labels = self.labels[language]
            ws.cell(row=start_row, column=1, value=labels['category'])
            ws.cell(row=start_row, column=2, value=labels['value'])
            
            for idx, (_, row) in enumerate(chart_data.iterrows(), start_row + 1):
                ws.cell(row=idx, column=1, value=str(row[categorical_col])[:30])  # Limit text length
                ws.cell(row=idx, column=2, value=float(row[numeric_col]))
            
            # Create bar chart
            chart = BarChart()
            chart.title = f"{numeric_col} by {categorical_col}"
            if hasattr(chart.y_axis, 'title'):
                chart.y_axis.title = numeric_col
            if hasattr(chart.x_axis, 'title'):
                chart.x_axis.title = categorical_col
            
            # Define data range
            data_range = Reference(ws, min_col=2, min_row=start_row, max_row=start_row + len(chart_data), max_col=2)
            categories = Reference(ws, min_col=1, min_row=start_row + 1, max_row=start_row + len(chart_data))
            
            chart.add_data(data_range, titles_from_data=True)
            chart.set_categories(categories)
            
            # Style the chart
            chart.width = 15
            chart.height = 10
            
            # Add chart to worksheet
            ws.add_chart(chart, f"D{start_row}")
            
            return start_row + 15
            
        except Exception as e:
            ws.cell(row=start_row, column=1, value=f"Could not create bar chart: {str(e)}")
            return start_row + 5
    
    def _create_pie_chart(self, ws, data: pd.DataFrame, start_row: int, language: str = 'uz') -> int:
        """Create a pie chart from data"""
        try:
            # Find best columns for pie chart
            numeric_col = data.select_dtypes(include=['int64', 'float64']).columns[0]
            categorical_col = data.select_dtypes(include=['object']).columns[0]
            
            # Prepare data (take top 8 rows for pie chart readability)
            chart_data = data.head(8)
            
            # Add data for chart
            labels = self.labels[language]
            ws.cell(row=start_row, column=1, value=labels['category'])
            ws.cell(row=start_row, column=2, value=labels['value'])
            
            for idx, (_, row) in enumerate(chart_data.iterrows(), start_row + 1):
                ws.cell(row=idx, column=1, value=str(row[categorical_col])[:20])
                ws.cell(row=idx, column=2, value=abs(float(row[numeric_col])))  # Use absolute values for pie chart
            
            # Create pie chart
            labels = self.labels[language]
            chart = PieChart()
            chart.title = f"{labels['distribution']}: {numeric_col}"
            
            # Define data range
            data_range = Reference(ws, min_col=2, min_row=start_row + 1, max_row=start_row + len(chart_data))
            categories = Reference(ws, min_col=1, min_row=start_row + 1, max_row=start_row + len(chart_data))
            
            chart.add_data(data_range)
            chart.set_categories(categories)
            
            # Style the chart
            chart.width = 12
            chart.height = 10
            
            # Add chart to worksheet
            ws.add_chart(chart, f"D{start_row}")
            
            return start_row + 15
            
        except Exception as e:
            ws.cell(row=start_row, column=1, value=f"Could not create pie chart: {str(e)}")
            return start_row + 5
    
    def _create_summary_sheet(self, wb: Workbook, data: pd.DataFrame, query: str, language: str = 'uz'):
        """Create summary sheet with data insights"""
        labels = self.labels[language]
        ws = wb.create_sheet(labels['summary_insights'])
        
        # Title
        ws['A1'] = labels['summary_insights']
        ws['A1'].font = Font(size=16, bold=True)
        
        current_row = 3
        
        # Query information
        ws[f'A{current_row}'] = labels['query_analysis']
        ws[f'A{current_row}'].font = Font(bold=True)
        current_row += 1
        
        ws[f'A{current_row}'] = f"{labels['original_query']} {query}"
        current_row += 1
        ws[f'A{current_row}'] = f"{labels['execution_time']} {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
        current_row += 2
        
        # Data statistics
        ws[f'A{current_row}'] = labels['data_statistics']
        ws[f'A{current_row}'].font = Font(bold=True)
        current_row += 1
        
        ws[f'A{current_row}'] = f"{labels['total_rows']} {len(data):,}"
        current_row += 1
        ws[f'A{current_row}'] = f"{labels['total_columns']} {len(data.columns)}"
        current_row += 1
        
        # Column information
        ws[f'A{current_row}'] = f"{labels['columns']} {', '.join(data.columns)}"
        current_row += 2
        
        # Numeric insights
        numeric_columns = data.select_dtypes(include=['int64', 'float64']).columns
        if len(numeric_columns) > 0:
            ws[f'A{current_row}'] = labels['numeric_insights']
            ws[f'A{current_row}'].font = Font(bold=True)
            current_row += 1
            
            for col in numeric_columns:
                ws[f'A{current_row}'] = f"• {col}:"
                current_row += 1
                ws[f'B{current_row}'] = f"  - {labels['average']}: {data[col].mean():.2f}"
                current_row += 1
                ws[f'B{current_row}'] = f"  - {labels['maximum']}: {data[col].max():.2f}"
                current_row += 1
                ws[f'B{current_row}'] = f"  - {labels['minimum']}: {data[col].min():.2f}"
                current_row += 1
                ws[f'B{current_row}'] = f"  - {labels['total']}: {data[col].sum():.2f}"
                current_row += 2
        
        # Auto-adjust column widths
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 80)
            ws.column_dimensions[column_letter].width = adjusted_width
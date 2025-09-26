"""
Bank Data Analyst Assistant - Main CLI Interface
Converts natural language queries to SQL and exports results to Excel with charts
"""

import click
import os
import sys
from datetime import datetime
from sql_generator import SQLGenerator
from query_executor import QueryExecutor
from excel_exporter import ExcelExporter


class BankDataAnalyst:
    def __init__(self):
        self.sql_generator = SQLGenerator()
        self.query_executor = QueryExecutor()
        self.excel_exporter = ExcelExporter()
        
    def process_query(self, natural_query: str, output_file: str | None = None) -> str | None:
        """
        Process natural language query and generate Excel report
        
        Args:
            natural_query: Natural language question in Uzbek/English
            output_file: Optional output filename
            
        Returns:
            Path to generated Excel file
        """
        
        print(f"\n🔍 Processing query: {natural_query}")
        
        # Step 1: Generate SQL from natural language
        sql_query = self.sql_generator.generate_sql(natural_query)
        if not sql_query:
            raise ValueError("Could not generate SQL query from natural language input")
        
        print(f"📝 Generated SQL:\n{sql_query.strip()}\n")
        
        # Step 2: Execute SQL query
        success, data, error = self.query_executor.execute_query(sql_query)
        if not success:
            raise ValueError(f"Query execution failed: {error}")
        
        if data is None or data.empty:
            print("⚠️  Query executed successfully but returned no results")
            return None
        
        print(f"✅ Query executed successfully! Retrieved {len(data)} rows with {len(data.columns)} columns")
        
        # Display sample results
        print("\n📊 Sample results (first 5 rows):")
        print(data.head().to_string(index=False))
        
        # Step 3: Export to Excel with charts
        excel_path = self.excel_exporter.export_to_excel(data, natural_query, output_file)
        
        print(f"\n💾 Excel report generated: {excel_path}")
        return excel_path
    
    def show_schema(self):
        """Display database schema information"""
        print("\n📋 Database Schema Information:")
        print(self.sql_generator.get_schema_info())
        
        # Show table statistics
        stats = self.query_executor.get_table_stats()
        print("\n📈 Current Database Statistics:")
        for table, count in stats.items():
            print(f"  • {table.capitalize()}: {count:,} records")


@click.command()
@click.option('--query', '-q', 
              help='Natural language query (e.g., "2024 yil iyun oyida Toshkent viloyati bo\'yicha jami tranzaksiyalar summasini ko\'rsat")')
@click.option('--output', '-o', 
              help='Output Excel filename (optional)')
@click.option('--interactive', '-i', is_flag=True, 
              help='Start interactive mode')
@click.option('--schema', '-s', is_flag=True, 
              help='Show database schema information')
def main(query, output, interactive, schema):
    """
    Bank Data Analyst Assistant - AI-powered natural language to SQL converter
    
    This tool converts natural language queries into SQL, executes them against
    a bank database, and exports results to Excel with visualizations.
    
    Examples:
        main.py -q "2024 yil iyun oyida Toshkent viloyati bo'yicha jami tranzaksiyalar"
        main.py --interactive
        main.py --schema
    """
    
    try:
        analyst = BankDataAnalyst()
        
        if schema:
            analyst.show_schema()
            return
        
        if interactive:
            print("\n🏦 Bank Data Analyst Assistant")
            print("=" * 50)
            print("Enter natural language queries in Uzbek or English.")
            print("Type 'exit', 'quit', or 'bye' to exit.")
            print("Type 'schema' to see database structure.")
            print("Type 'examples' to see sample queries.")
            print("=" * 50)
            
            while True:
                try:
                    user_query = input("\n💬 Enter your query: ").strip()
                    
                    if not user_query:
                        continue
                    
                    if user_query.lower() in ['exit', 'quit', 'bye']:
                        print("👋 Goodbye!")
                        break
                    
                    if user_query.lower() == 'schema':
                        analyst.show_schema()
                        continue
                    
                    if user_query.lower() == 'examples':
                        show_examples()
                        continue
                    
                    # Process the query
                    excel_path = analyst.process_query(user_query, output)
                    if excel_path:
                        print(f"\n🎉 Analysis complete! Check the file: {excel_path}")
                        print("📊 The Excel file contains:")
                        print("   • Query Results (raw data)")
                        print("   • Charts & Visualizations")  
                        print("   • Summary & Insights")
                    
                except KeyboardInterrupt:
                    print("\n👋 Goodbye!")
                    break
                except Exception as e:
                    print(f"\n❌ Error: {str(e)}")
                    continue
        
        elif query:
            # Single query mode
            excel_path = analyst.process_query(query, output)
            if excel_path:
                print(f"\n🎉 Analysis complete! Excel file saved to: {excel_path}")
            
        else:
            # Show help if no arguments provided
            ctx = click.get_current_context()
            click.echo(ctx.get_help())
            
    except Exception as e:
        print(f"\n❌ Fatal Error: {str(e)}")
        sys.exit(1)


def show_examples():
    """Display example queries"""
    print("\n📚 Example Queries:")
    print("=" * 50)
    
    examples = [
        "2024 yil iyun oyida Toshkent viloyati bo'yicha jami tranzaksiyalar summasini ko'rsat",
        "Eng ko'p mijozlarga ega viloyatlar statistikasini ko'rsat",
        "2023 yil dekabr oyida eng ko'p tranzaksiya bo'lgan mijozlarni ko'rsat",
        "Andijon viloyati bo'yicha hisoblar statistikasi",
        "Oxirgi 6 oy ichidagi tranzaksiyalar by type",
        "Show total transactions for June 2024 in Tashkent region",
        "Top clients with highest account balances"
    ]
    
    for i, example in enumerate(examples, 1):
        print(f"   {i}. {example}")
    
    print("\n💡 Tips:")
    print("   • You can ask in Uzbek or English")
    print("   • Mention specific regions, dates, and time periods")
    print("   • Ask for statistics, summaries, or comparisons")


if __name__ == "__main__":
    main()
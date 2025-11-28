"""
P6 AI Co-Pilot - ENHANCED PROFESSIONAL VERSION
With XER Generation, S-Curves, Histograms, and Advanced Features
"""
import pandas as pd
import os
import sys
from document_ai.pdf_analyzer import PDFAnalyzer
from project_builder.activity_creator import ActivityCreator
from exporters.excel_reporter import ExcelReporter
from p6_integration.xer_generator import XERGenerator
from exporters.chart_generator import ChartGenerator

class ProfessionalP6AICoPilot:
    def __init__(self):
        print("🚀 PROFESSIONAL P6 AI CO-PILOT INITIALIZED!")
        self.document_ai = PDFAnalyzer()
        self.project_builder = ActivityCreator()
        self.excel_reporter = ExcelReporter()
        self.xer_generator = XERGenerator()
        self.chart_generator = ChartGenerator()
    
    def process_complete_project(self, document_paths, project_name=None):
        """
        COMPLETE PROJECT PROCESSING:
        Documents → Analysis → P6 Project → XER + Excel + Charts
        """
        print("=" * 70)
        print("🤖 PROFESSIONAL P6 AI CO-PILOT - COMPLETE WORKFLOW")
        print("=" * 70)
        
        # Step 1: Document Analysis
        print("\n📄 STEP 1: AI DOCUMENT ANALYSIS")
        print("-" * 40)
        analyzed_data = self.document_ai.analyze_document(document_paths[0] if document_paths else None)
        
        if not analyzed_data:
            print("  ⚠️  No document data found, using AI-generated project")
            analyzed_data = self._create_sample_analysis(project_name)
        
        # Step 2: Project Building
        print("\n🏗️ STEP 2: AI PROJECT BUILDING")
        print("-" * 40)
        project_data = self.project_builder.build_project(analyzed_data)
        
        if project_name:
            project_data['project_info']['name'] = project_name
        
        # Step 3: Generate All Outputs
        print("\n📊 STEP 3: GENERATING PROFESSIONAL OUTPUTS")
        print("-" * 40)
        
        outputs = {}
        
        # 3.1 Excel Report
        outputs['excel_report'] = self.excel_reporter.generate_comprehensive_report(project_data)
        
        # 3.2 P6 XER File
        outputs['xer_file'] = self.xer_generator.generate_xer_file(project_data)
        
        # 3.3 Professional Charts
        outputs['charts'] = self.chart_generator.generate_all_charts(project_data)
        
        # 3.4 XER Summary
        outputs['xer_summary'] = self.xer_generator.generate_xer_summary(outputs['xer_file'])
        
        # Add project summary
        outputs['project_summary'] = {
            'project_name': project_data['project_info']['name'],
            'total_activities': project_data['total_activities'],
            'total_duration': project_data['total_duration'],
            'total_cost': project_data['total_cost'],
            'resources_used': len(set(act['resource'] for act in project_data['activities']))
        }
        
        return {
            'project_data': project_data,
            'outputs': outputs,
            'success': True
        }
    
    def _create_sample_analysis(self, project_name):
        """Create sample analysis data if no document provided"""
        return {
            'project_info': {
                'name': project_name or 'AI Generated Construction Project',
                'duration': 180,
                'budget': 2500000
            },
            'activities': [
                {'name': 'Site Preparation', 'duration': 15, 'original_name': 'Site Preparation'},
                {'name': 'Foundation Work', 'duration': 20, 'original_name': 'Foundation Work'},
                {'name': 'Structural Steel', 'duration': 30, 'original_name': 'Structural Steel'},
                {'name': 'Electrical Installation', 'duration': 25, 'original_name': 'Electrical Installation'},
                {'name': 'Plumbing Work', 'duration': 18, 'original_name': 'Plumbing Work'},
                {'name': 'Interior Finishing', 'duration': 35, 'original_name': 'Interior Finishing'}
            ],
            'resources': [
                'Project Manager', 'Site Team', 'Concrete Crew', 'Steel Workers',
                'Electrical Team', 'Plumbing Team', 'Finishing Crew'
            ],
            'raw_content': 'AI Generated Project Specifications'
        }

def main():
    """Professional version with all features"""
    copilot = ProfessionalP6AICoPilot()
    
    # Use our sample document or create a new one
    documents = ['sample_construction_project.pdf.txt']
    
    # Ensure sample document exists
    if not os.path.exists('sample_construction_project.pdf.txt'):
        print("❌ Sample document not found. Please create it first.")
        return
    
    print("🚀 Starting Professional P6 AI Co-Pilot...")
    print("This will generate:")
    print("  ✅ Primavera P6 XER file (direct P6 import)")
    print("  ✅ Comprehensive Excel reports")
    print("  ✅ Professional S-curves")
    print("  ✅ Resource histograms")
    print("  ✅ Cost distribution charts")
    print()
    
    result = copilot.process_complete_project(documents, "Professional AI Project")
    
    if result['success']:
        outputs = result['outputs']
        project = result['project_data']
        
        print("\n🎉 PROFESSIONAL PROJECT GENERATION COMPLETE!")
        print("=" * 60)
        
        print(f"📋 PROJECT: {outputs['project_summary']['project_name']}")
        print(f"📊 Activities: {outputs['project_summary']['total_activities']}")
        print(f"⏱️  Duration: {outputs['project_summary']['total_duration']} days")
        print(f"💰 Total Cost: ${outputs['project_summary']['total_cost']:,}")
        print(f"👥 Resources: {outputs['project_summary']['resources_used']} teams")
        
        print(f"\n📁 GENERATED FILES:")
        print(f"   📄 Excel Report: {outputs['excel_report']}")
        print(f"   🏗️  P6 XER File: {outputs['xer_file']}")
        
        if outputs.get('xer_summary') and not outputs['xer_summary'].get('error'):
            print(f"   📊 XER Summary: {outputs['xer_summary']['total_records']} records across {len(outputs['xer_summary']['tables'])} tables")
        
        if outputs.get('charts'):
            print(f"   📈 Charts:")
            for chart_type, chart_file in outputs['charts'].items():
                if chart_file:
                    print(f"      - {chart_type}: {chart_file}")
        
        print(f"\n🎯 NEXT STEPS:")
        print(f"   1. Import '{outputs['xer_file']}' directly into Primavera P6")
        print(f"   2. Review '{outputs['excel_report']}' for detailed analysis")
        print(f"   3. Use the charts for presentations and reporting")
        
    else:
        print("❌ Project generation failed")

if __name__ == "__main__":
    main()

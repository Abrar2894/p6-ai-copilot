#!/usr/bin/env python3
"""
P6 AI Co-Pilot - Ultimate Enhanced Version
Complete project management system with Primavera P6 export
"""

import sys
import os

# Add engines to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'engines'))

from engines.one_command_engine_enhanced import OneCommandEngine

def main():
    if len(sys.argv) < 2:
        print("🚀 P6 AI CO-PILOT - ENHANCED VERSION")
        print("=====================================")
        print("Usage:")
        print("  python main_ultimate_enhanced.py demo")
        print("  python main_ultimate_enhanced.py <project_file.txt> <project_name>")
        print("  python main_ultimate_enhanced.py <file1> <file2> ... <project_name>")
        print("\nExamples:")
        print("  python main_ultimate_enhanced.py demo")
        print("  python main_ultimate_enhanced.py my_project.txt 'Office Building'")
        print("  python main_ultimate_enhanced.py schedule.xlsx boq.pdf 'Construction Project'")
        return
    
    if sys.argv[1] == 'demo':
        run_demo()
    else:
        if len(sys.argv) < 3:
            print("❌ Error: Please provide project name")
            return
        
        project_files = sys.argv[1:-1]
        project_name = sys.argv[-1]
        run_project(project_files, project_name)

def run_demo():
    """Run a quick demo"""
    print("🚀 QUICK DEMO MODE - ENHANCED P6 EXPORT")
    print("========================================")
    
    # Create a sample project file
    sample_content = """PROJECT: Demo Office Building

ACTIVITIES:
A100: Site Preparation (15 days)
A101: Foundation Work (20 days) 
A102: Structural Steel (30 days)
A103: Electrical Installation (25 days)
A104: Finishing Work (40 days)

DEPENDENCIES:
A101 follows A100
A102 follows A101
A103 follows A102
A104 follows A103

RESOURCES:
ENG1: Senior Engineer
LAB1: Construction Labor
CRANE1: Tower Crane
"""
    
    with open('demo_project.txt', 'w') as f:
        f.write(sample_content)
    
    print("📁 Created demo project file: demo_project.txt")
    
    # Run the enhanced one-command engine
    engine = OneCommandEngine()
    result = engine.run_quick_project(['demo_project.txt'], "Demo Office Building")
    
    print(f"✅ Enhanced demo completed: {result['project_name']}")
    
    # Clean up
    if os.path.exists('demo_project.txt'):
        os.remove('demo_project.txt')

def run_project(project_files, project_name):
    """Run a real project"""
    print(f"🚀 PROCESSING PROJECT: {project_name}")
    print(f"📁 Files: {project_files}")
    
    # Verify files exist
    for file_path in project_files:
        if not os.path.exists(file_path):
            print(f"❌ Error: File not found - {file_path}")
            return
    
    # Run the enhanced one-command engine
    engine = OneCommandEngine()
    result = engine.run_quick_project(project_files, project_name)
    
    print(f"✅ Project completed: {project_name}")
    print(f"📦 P6 Export ready in: ./p6_export/download/p6_project_export.zip")
    print("🎉 You can now download and import this into Primavera P6!")

if __name__ == "__main__":
    main()

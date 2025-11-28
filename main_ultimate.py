"""
P6 AI CO-PILOT - ULTIMATE ENTERPRISE VERSION
Complete Project Management AI System with All Phases
"""
import os
import sys
from engines.one_command_engine import OneCommandEngine

def main():
    print("🚀 P6 AI CO-PILOT - ULTIMATE ENTERPRISE VERSION")
    print("=" * 80)
    print("COMPLETE PROJECT MANAGEMENT AI SYSTEM")
    print("=" * 80)
    print()
    
    # Initialize the one command engine
    engine = OneCommandEngine()
    
    # Example document paths - replace with your actual documents
    document_paths = [
        'construction_project.txt',
        'it_software_project.txt', 
        'manufacturing_project.txt'
    ]
    
    # Check which documents exist
    existing_documents = [doc for doc in document_paths if os.path.exists(doc)]
    
    if not existing_documents:
        print("❌ No document files found. Please create some test documents first.")
        print("   Example: construction_project.txt, it_software_project.txt, etc.")
        return
    
    print(f"📄 Found {len(existing_documents)} document(s) to process")
    
    # Run complete project generation
    project_name = "Ultimate AI Generated Project"
    
    try:
        result = engine.run_complete_project_generation(
            existing_documents,
            project_name
        )
        
        print("\n🎉 ULTIMATE PROJECT GENERATION SUCCESSFUL!")
        print("=" * 60)
        print("Your enterprise-grade P6 project is ready!")
        print()
        print("📊 WHAT WAS GENERATED:")
        print("  ✅ Complete project schedule with CPM analysis")
        print("  ✅ Resource management with leveling")
        print("  ✅ Cost engineering with EVM")
        print("  ✅ Progress tracking system")
        print("  ✅ Professional reports and dashboards")
        print("  ✅ Primavera P6 export package")
        print("  ✅ Risk analysis and recovery planning")
        print()
        print("🚀 READY FOR PRIMAVERA P6:")
        print("   Import the XER file directly into Primavera P6")
        print("   All activities, resources, and dependencies are included")
        print()
        print("💼 ENTERPRISE FEATURES:")
        print("   • Multi-sector project templates")
        print("   • Advanced resource optimization")
        print("   • Earned Value Management")
        print("   • Delay analysis and recovery planning")
        print("   • Professional client reporting")
        print("   • Web interface ready")
        
    except Exception as e:
        print(f"❌ Project generation failed: {e}")
        import traceback
        traceback.print_exc()

def quick_demo():
    """Run a quick demo with sample data"""
    print("\n🚀 QUICK DEMO MODE")
    print("=" * 40)
    
    engine = OneCommandEngine()
    
    # Create a simple test document if none exist
    if not any(os.path.exists(doc) for doc in ['construction_project.txt', 'demo_project.txt']):
        print("📝 Creating demo project document...")
        with open('demo_project.txt', 'w') as f:
            f.write("""DEMO PROJECT: Office Building
DURATION: 180 days
BUDGET: $2,000,000

ACTIVITIES:
1. Site Preparation - Duration: 15 days
2. Foundation Work - Duration: 20 days
3. Structural Steel - Duration: 30 days
4. MEP Installation - Duration: 25 days
5. Interior Finishing - Duration: 35 days

RESOURCES:
- Project Manager
- Construction Crew
- Electrical Team
- Plumbing Team
- Finishing Crew
""")
    
    result = engine.run_quick_project(['demo_project.txt'], "Demo Office Building")
    print(f"✅ Quick demo completed: {result['project_name']}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == 'demo':
        quick_demo()
    else:
        main()

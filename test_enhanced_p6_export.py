from engines.one_command_engine_enhanced import OneCommandEngine
import os

def main():
    print('=== TESTING ENHANCED P6 EXPORT SYSTEM ===')
    
    # Create a sample project file
    sample_content = """
    PROJECT: Enhanced Test Project
    
    ACTIVITIES:
    A100: Design Phase (20 days)
    A101: Permit Approval (30 days) 
    A102: Site Preparation (25 days)
    A103: Foundation (35 days)
    A104: Structure (45 days)
    
    DEPENDENCIES:
    A101 follows A100
    A102 follows A101
    A103 follows A102
    A104 follows A103
    """
    
    with open('enhanced_test_project.txt', 'w') as f:
        f.write(sample_content)
    
    print('📁 Created enhanced test project file')
    
    # Test the enhanced one-command engine
    one_command = OneCommandEngine()
    
    print('\n🚀 EXECUTING ENHANCED ONE-COMMAND PROJECT...')
    result = one_command.run_quick_project(['enhanced_test_project.txt'], "Enhanced Test Building")
    
    print('\n📊 ENHANCED PROJECT RESULTS:')
    print(f"Project Name: {result['project_name']}")
    print(f"Activities: {len(result['activities'])}")
    print(f"Duration: {result['schedule']['duration']} days")
    print(f"Critical Path: {' -> '.join(result['schedule']['critical_path'])}")
    
    print('\n📦 ENHANCED P6 EXPORT PACKAGE:')
    export = result['export_package']
    print(f"P6 XML: {export.get('p6_xml', 'N/A')}")
    print(f"XER File: {export.get('xer', 'N/A')}")
    
    print('\n📥 DOWNLOAD PACKAGE:')
    download = result.get('download_info', {})
    print(f"ZIP Package: {download.get('package_path', 'N/A')}")
    print(f"File Size: {download.get('file_size', 0)} bytes")
    
    # Check if files were actually created
    print('\n🔍 VERIFYING ENHANCED EXPORT FILES:')
    if os.path.exists('p6_export'):
        files = []
        for root, dirs, filenames in os.walk('p6_export'):
            for filename in filenames:
                files.append(os.path.join(root, filename))
        
        print(f"Found {len(files)} files in export folder:")
        for file in sorted(files):
            file_size = os.path.getsize(file)
            print(f"  - {file} ({file_size} bytes)")
    
    # Clean up
    if os.path.exists('enhanced_test_project.txt'):
        os.remove('enhanced_test_project.txt')
        print('\n🧹 Cleaned up test files')

if __name__ == "__main__":
    main()

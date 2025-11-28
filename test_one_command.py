from engines.one_command_engine import OneCommandEngine
import os

def main():
    print('=== TESTING ONE COMMAND ENGINE ===')
    
    # Create a sample project file
    sample_content = """
    PROJECT: Office Building Construction
    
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
    """
    
    with open('test_project.txt', 'w') as f:
        f.write(sample_content)
    
    print('📁 Created test project file')
    
    # Test the one-command engine
    one_command = OneCommandEngine()
    
    print('\n🚀 EXECUTING ONE-COMMAND PROJECT...')
    result = one_command.run_quick_project(['test_project.txt'], "Test Office Building")
    
    print('\n📊 PROJECT RESULTS:')
    print(f"Project Name: {result['project_name']}")
    print(f"Activities: {len(result['activities'])}")
    print(f"Duration: {result['schedule']['duration']} days")
    print(f"Critical Path: {' -> '.join(result['schedule']['critical_path'])}")
    
    print('\n📦 EXPORT PACKAGE:')
    export = result['export_package']
    print(f"Files created: {export['files_created']}")
    print(f"Export location: ./p6_export/")
    
    # Check if files were actually created
    print('\n🔍 VERIFYING EXPORT FILES:')
    if os.path.exists('p6_export'):
        files = []
        for root, dirs, filenames in os.walk('p6_export'):
            for filename in filenames:
                files.append(os.path.join(root, filename))
        
        print(f"Found {len(files)} files in export folder:")
        for file in files:
            print(f"  - {file}")
    
    # Clean up
    if os.path.exists('test_project.txt'):
        os.remove('test_project.txt')
        print('\n🧹 Cleaned up test files')

if __name__ == "__main__":
    main()

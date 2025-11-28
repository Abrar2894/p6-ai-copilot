from engines.ai_document_extractor import AIDocumentExtractor
import os

def main():
    print('=== TESTING AI DOCUMENT EXTRACTOR ===')
    extractor = AIDocumentExtractor()
    
    # Create a sample text file for testing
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
    
    MILESTONES:
    M100: Design Complete
    M101: Construction Start
    M102: Project Complete
    """
    
    with open('sample_project.txt', 'w') as f:
        f.write(sample_content)
    
    print('📁 Created sample project document: sample_project.txt')
    
    # Test text extraction
    print('\n1. EXTRACTING FROM TEXT FILE:')
    result = extractor.extract_data('sample_project.txt')
    print(f"Extraction result: {result['document_type']}")
    print(f"Activities found: {result['activities_found']}")
    print(f"Dependencies found: {result['dependencies_found']}")
    
    # Test document analysis
    print('\n2. DOCUMENT ANALYSIS:')
    analysis = extractor.analyze_document('sample_project.txt')
    print(f"Completeness score: {analysis['content_analysis']['completeness_score']}%")
    print(f"Data quality: {analysis['content_analysis']['data_quality']}")
    print("Recommendations:")
    for rec in analysis['content_analysis']['recommendations']:
        print(f"  - {rec}")
    
    # Test data export for scheduling
    print('\n3. DATA FOR SCHEDULING:')
    scheduling_data = extractor.get_extracted_data_for_scheduling()
    print(f"Total activities: {scheduling_data['metadata']['total_activities']}")
    print(f"Total dependencies: {scheduling_data['metadata']['total_dependencies']}")
    print("Activities extracted:")
    for activity_id, activity in scheduling_data['activities'].items():
        print(f"  - {activity_id}: {activity.get('name', 'Unknown')}")
    
    # Test auto WBS generation
    print('\n4. AUTO WBS GENERATION:')
    if scheduling_data['activities']:
        wbs = extractor.auto_generate_wbs(scheduling_data['activities'])
        print("Generated WBS structure:")
        for wbs_code, wbs_info in wbs.items():
            print(f"  {wbs_code}: {wbs_info['name']}")
    
    # Test with non-existent file
    print('\n5. ERROR HANDLING TEST:')
    error_result = extractor.extract_data('non_existent_file.pdf')
    print(f"Error result: {error_result}")
    
    # Clean up
    if os.path.exists('sample_project.txt'):
        os.remove('sample_project.txt')
        print('\n🧹 Cleaned up test files')

if __name__ == "__main__":
    main()

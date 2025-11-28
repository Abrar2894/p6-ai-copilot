from engines.calendar_detector import CalendarDetector
from engines.currency_detector import CurrencyDetector
from engines.ai_document_extractor import AIDocumentExtractor

def main():
    print('=== TESTING CALENDAR & CURRENCY DETECTION ===')
    
    # Test documents with different calendar and currency information
    test_documents = [
        {
            'name': 'US Construction Project',
            'content': """
            PROJECT: Office Building Construction in New York
            WORK SCHEDULE: Monday to Friday, 7:00 AM to 6:00 PM
            BUDGET: $5,000,000 USD
            Working on Saturdays as needed.
            Closed on public holidays.
            """,
            'expected_currency': 'USD',
            'expected_calendar': [1,1,1,1,1,1,0]  # Mon-Sat
        },
        {
            'name': 'UAE Retail Project', 
            'content': """
            PROJECT: Dubai Mall Construction
            WORK HOURS: 7 AM to 7 PM, Six days a week
            COST: AED 50,000,000
            Friday is holiday.
            """,
            'expected_currency': 'AED',
            'expected_calendar': [1,1,1,1,1,1,0]  # Mon-Sat
        },
        {
            'name': 'European IT Project',
            'content': """
            PROJECT: Software Development - Germany
            WORKING HOURS: 9:00 - 18:00 Monday to Friday
            BUDGET: €500,000
            No weekend work.
            """,
            'expected_currency': 'EUR', 
            'expected_calendar': [1,1,1,1,1,0,0]  # Mon-Fri
        }
    ]
    
    calendar_detector = CalendarDetector()
    currency_detector = CurrencyDetector()
    ai_extractor = AIDocumentExtractor()
    
    for test in test_documents:
        print(f"\n🧪 TESTING: {test['name']}")
        print("=" * 50)
        
        # Test calendar detection
        calendar_info = calendar_detector.detect_calendar_type(test['name'], test['content'])
        print(f"📅 Detected Calendar: {calendar_info['work_week']}")
        print(f"   Work Hours: {calendar_info['work_hours']['start']}:00-{calendar_info['work_hours']['end']}:00")
        print(f"   Confidence: {calendar_info['confidence']}")
        print(f"   Source: {calendar_info['source']}")
        
        # Test currency detection  
        currency_info = currency_detector.detect_currency_with_context(test['content'], test['name'])
        print(f"💰 Detected Currency: {currency_info['currency']} ({currency_info['symbol']})")
        print(f"   Confidence: {currency_info['confidence']}")
        print(f"   Source: {currency_info['source']}")
        
        # Test integrated detection
        integrated = ai_extractor.extract_calendar_and_currency(test['content'], test['name'])
        print(f"🔗 Integrated Detection:")
        print(f"   Calendar: {integrated['calendar']['work_week']}")
        print(f"   Currency: {integrated['currency']['currency']}")
        
        # Verify expectations
        calendar_match = calendar_info['work_week'] == test['expected_calendar']
        currency_match = currency_info['currency'] == test['expected_currency']
        
        print(f"✅ Calendar Match: {calendar_match}")
        print(f"✅ Currency Match: {currency_match}")
        
        if calendar_match and currency_match:
            print("🎉 ALL DETECTIONS CORRECT!")
        else:
            print("❌ Some detections need improvement")

if __name__ == "__main__":
    main()

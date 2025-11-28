import re

class CurrencyDetector:
    def __init__(self):
        self.currency_patterns = {
            'USD': [r'\$', r'US\$', r'USD', r'US\s*Dollar'],
            'EUR': [r'€', r'EUR', r'Euro'],
            'GBP': [r'£', r'GBP', r'Pound'],
            'INR': [r'₹', r'INR', r'Rs\.', r'Rupees'],
            'AUD': [r'A\$', r'AUD'],
            'CAD': [r'C\$', r'CAD'],
            'JPY': [r'¥', r'JPY', r'Yen'],
            'CNY': [r'¥', r'CNY', r'Yuan'],
            'AED': [r'AED', r'Dirham'],
            'SAR': [r'SAR', r'Riyal'],
            'QAR': [r'QAR', r'Qatari Riyal']
        }
        
    def detect_currency(self, content):
        """Detect currency from document content"""
        print("💰 Analyzing document for currency information...")
        
        currency_counts = {}
        total_matches = 0
        
        # Count occurrences of each currency pattern
        for currency, patterns in self.currency_patterns.items():
            count = 0
            for pattern in patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                count += len(matches)
                total_matches += len(matches)
            
            if count > 0:
                currency_counts[currency] = count
        
        if not currency_counts:
            print("  💡 No currency detected, using default: USD")
            return {'currency': 'USD', 'symbol': '$', 'confidence': 'low', 'source': 'default'}
        
        # Find the most common currency
        detected_currency = max(currency_counts.items(), key=lambda x: x[1])
        currency_code = detected_currency[0]
        confidence = 'high' if detected_currency[1] > 2 else 'medium'
        
        # Get symbol for the currency
        currency_symbols = {
            'USD': '$', 'EUR': '€', 'GBP': '£', 'INR': '₹',
            'AUD': 'A$', 'CAD': 'C$', 'JPY': '¥', 'CNY': '¥',
            'AED': 'AED', 'SAR': 'SAR', 'QAR': 'QAR'
        }
        
        result = {
            'currency': currency_code,
            'symbol': currency_symbols.get(currency_code, currency_code),
            'confidence': confidence,
            'occurrences': detected_currency[1],
            'total_currency_matches': total_matches,
            'source': 'document_analysis'
        }
        
        print(f"  💰 Detected currency: {currency_code} ({result['symbol']}) with {confidence} confidence")
        return result
    
    def detect_from_cost_patterns(self, content):
        """Detect currency from cost patterns in text"""
        cost_patterns = [
            r'(?:USD|EUR|GBP|INR|AUD|CAD|JPY|CNY|AED|SAR|QAR)\s*[\d,]+',
            r'[\d,]+\.?\d*\s*(?:USD|EUR|GBP|INR|AUD|CAD|JPY|CNY|AED|SAR|QAR)',
            r'[$€£₹]\s*[\d,]+\.?\d*',
            r'[\d,]+\.?\d*\s*[$€£₹]'
        ]
        
        found_currencies = set()
        
        for pattern in cost_patterns:
            matches = re.findall(pattern, content, re.IGNORECASE)
            for match in matches:
                # Extract currency code or symbol
                for currency, patterns in self.currency_patterns.items():
                    for currency_pattern in patterns:
                        if re.search(currency_pattern, match, re.IGNORECASE):
                            found_currencies.add(currency)
                            break
        
        if found_currencies:
            # Return the first found currency (most likely the primary one)
            primary_currency = list(found_currencies)[0]
            currency_symbols = {
                'USD': '$', 'EUR': '€', 'GBP': '£', 'INR': '₹',
                'AUD': 'A$', 'CAD': 'C$', 'JPY': '¥', 'CNY': '¥'
            }
            
            return {
                'currency': primary_currency,
                'symbol': currency_symbols.get(primary_currency, primary_currency),
                'confidence': 'high',
                'source': 'cost_patterns',
                'found_in_cost_patterns': True
            }
        
        return None
    
    def detect_currency_with_context(self, content, project_location=None):
        """Detect currency with geographic context"""
        # Geographic currency mapping
        location_currency_map = {
            'usa': 'USD', 'united states': 'USD', 'us': 'USD',
            'europe': 'EUR', 'germany': 'EUR', 'france': 'EUR', 'spain': 'EUR',
            'uk': 'GBP', 'united kingdom': 'GBP', 'britain': 'GBP',
            'india': 'INR',
            'australia': 'AUD',
            'canada': 'CAD',
            'japan': 'JPY',
            'china': 'CNY',
            'uae': 'AED', 'dubai': 'AED',
            'saudi arabia': 'SAR',
            'qatar': 'QAR'
        }
        
        # Try document analysis first
        document_currency = self.detect_currency(content)
        cost_pattern_currency = self.detect_from_cost_patterns(content)
        
        # If we have high confidence from document, use that
        if document_currency['confidence'] == 'high':
            return document_currency
        
        if cost_pattern_currency:
            return cost_pattern_currency
        
        # Try geographic detection
        if project_location:
            location_lower = project_location.lower()
            for location, currency in location_currency_map.items():
                if location in location_lower:
                    currency_symbols = {
                        'USD': '$', 'EUR': '€', 'GBP': '£', 'INR': '₹',
                        'AUD': 'A$', 'CAD': 'C$', 'JPY': '¥', 'CNY': '¥'
                    }
                    
                    return {
                        'currency': currency,
                        'symbol': currency_symbols.get(currency, currency),
                        'confidence': 'medium',
                        'source': 'geographic',
                        'detected_location': location
                    }
        
        # Fallback to document analysis result
        return document_currency

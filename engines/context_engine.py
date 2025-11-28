class ContextEngine:
    def __init__(self):
        self.context = {}
    
    def set_context(self, key, value):
        """Set context information"""
        self.context[key] = value
    
    def get_context(self, key=None):
        """Get context information"""
        if key:
            return self.context.get(key)
        return self.context
    
    def clear_context(self):
        """Clear all context"""
        self.context = {}

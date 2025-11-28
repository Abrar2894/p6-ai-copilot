class RelationshipsEngine:
    def __init__(self):
        self.dependencies = {}
        self.dependency_types = ['FS', 'SS', 'FF', 'SF']  # Finish-Start, Start-Start, Finish-Finish, Start-Finish
        self.lags = {}
    
    def add_dependency(self, task_id, depends_on, dependency_type='FS', lag=0):
        """Add dependency with type and lag/lead"""
        if task_id not in self.dependencies:
            self.dependencies[task_id] = []
        
        dependency = {
            'predecessor': depends_on,
            'type': dependency_type,
            'lag': lag
        }
        
        self.dependencies[task_id].append(dependency)
        
        # Store lag separately for easy access
        lag_key = f"{depends_on}->{task_id}"
        self.lags[lag_key] = lag
        
        print(f"✅ Added {dependency_type} dependency: {depends_on} -> {task_id} (lag: {lag} days)")
        return True
    
    def add_fs_dependency(self, task_id, depends_on, lag=0):
        """Add Finish-to-Start dependency"""
        return self.add_dependency(task_id, depends_on, 'FS', lag)
    
    def add_ss_dependency(self, task_id, depends_on, lag=0):
        """Add Start-to-Start dependency"""
        return self.add_dependency(task_id, depends_on, 'SS', lag)
    
    def add_ff_dependency(self, task_id, depends_on, lag=0):
        """Add Finish-to-Finish dependency"""
        return self.add_dependency(task_id, depends_on, 'FF', lag)
    
    def add_sf_dependency(self, task_id, depends_on, lag=0):
        """Add Start-to-Finish dependency"""
        return self.add_dependency(task_id, depends_on, 'SF', lag)
    
    def get_dependencies(self, task_id):
        """Get all dependencies for a task"""
        return self.dependencies.get(task_id, [])
    
    def get_predecessors(self, task_id):
        """Get all predecessors for a task"""
        deps = self.get_dependencies(task_id)
        return [dep['predecessor'] for dep in deps]
    
    def get_successors(self, task_id):
        """Get all tasks that depend on this task"""
        successors = []
        for successor_id, dependencies in self.dependencies.items():
            for dep in dependencies:
                if dep['predecessor'] == task_id:
                    successors.append({
                        'task': successor_id,
                        'type': dep['type'],
                        'lag': dep['lag']
                    })
        return successors
    
    def remove_dependency(self, task_id, depends_on, dependency_type=None):
        """Remove a dependency"""
        if task_id not in self.dependencies:
            return False
        
        if dependency_type:
            # Remove specific dependency type
            self.dependencies[task_id] = [
                dep for dep in self.dependencies[task_id] 
                if not (dep['predecessor'] == depends_on and dep['type'] == dependency_type)
            ]
        else:
            # Remove all dependencies between these tasks
            self.dependencies[task_id] = [
                dep for dep in self.dependencies[task_id] 
                if dep['predecessor'] != depends_on
            ]
        
        # Clean up lags
        lag_key = f"{depends_on}->{task_id}"
        if lag_key in self.lags:
            del self.lags[lag_key]
        
        return True
    
    def validate_network(self, tasks):
        """Validate that the dependency network doesn't have loops"""
        print("🔍 Validating dependency network...")
        
        # Check for missing tasks
        for task_id, dependencies in self.dependencies.items():
            if task_id not in tasks:
                return False, f"Task {task_id} not found in task list"
            for dep in dependencies:
                if dep['predecessor'] not in tasks:
                    return False, f"Predecessor {dep['predecessor']} for task {task_id} not found"
        
        # Simple loop detection (basic implementation)
        visited = set()
        
        def has_loop(task, path):
            if task in path:
                return True, path + [task]
            if task in visited:
                return False, []
            
            visited.add(task)
            path.append(task)
            
            for successor_info in self.get_successors(task):
                successor = successor_info['task']
                loop_found, loop_path = has_loop(successor, path.copy())
                if loop_found:
                    return True, loop_path
            
            return False, []
        
        for task_id in tasks:
            loop_found, loop_path = has_loop(task_id, [])
            if loop_found:
                return False, f"Loop detected: {' -> '.join(loop_path)}"
        
        return True, "Network is valid"
    
    def calculate_impact(self, task_id, delay_days):
        """Calculate impact of a task delay on successors"""
        impacted_tasks = {}
        
        def propagate_delay(current_task, current_delay, path):
            if current_task in path:  # Avoid infinite loops
                return
            
            path.append(current_task)
            
            for successor_info in self.get_successors(current_task):
                successor = successor_info['task']
                dep_type = successor_info['type']
                lag = successor_info['lag']
                
                # Calculate delay based on dependency type
                if dep_type == 'FS':  # Finish-to-Start
                    successor_delay = max(0, current_delay - lag)
                elif dep_type == 'SS':  # Start-to-Start
                    successor_delay = current_delay
                elif dep_type == 'FF':  # Finish-to-Finish
                    successor_delay = current_delay
                else:  # SF: Start-to-Finish
                    successor_delay = -current_delay  # Negative impact
                
                if successor_delay > 0:
                    if successor not in impacted_tasks:
                        impacted_tasks[successor] = {
                            'delay': successor_delay,
                            'path': path.copy()
                        }
                    else:
                        # Take the maximum delay
                        impacted_tasks[successor]['delay'] = max(
                            impacted_tasks[successor]['delay'], 
                            successor_delay
                        )
                    
                    # Propagate to further successors
                    propagate_delay(successor, successor_delay, path.copy())
        
        propagate_delay(task_id, delay_days, [])
        return impacted_tasks
    
    def export_for_cpm(self):
        """Export dependencies in CPM format (simplified for FS only)"""
        cpm_dependencies = {}
        for task_id, dependencies in self.dependencies.items():
            # For CPM, we typically use FS dependencies
            fs_predecessors = [
                dep['predecessor'] for dep in dependencies 
                if dep['type'] == 'FS'
            ]
            if fs_predecessors:
                cpm_dependencies[task_id] = fs_predecessors
        return cpm_dependencies
    
    def print_dependency_report(self):
        """Print a comprehensive dependency report"""
        print("\n📋 DEPENDENCY REPORT")
        print("=" * 60)
        
        for task_id, dependencies in self.dependencies.items():
            if dependencies:
                print(f"{task_id} depends on:")
                for dep in dependencies:
                    lag_info = f" (lag: {dep['lag']} days)" if dep['lag'] != 0 else ""
                    print(f"  └─ {dep['predecessor']} [{dep['type']}]{lag_info}")
            else:
                print(f"{task_id}: No dependencies")
        
        print(f"\n📊 Summary: {len(self.dependencies)} tasks with dependencies")

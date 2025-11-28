class CPMEngine:
    def __init__(self):
        self.schedule_data = {}
    
    def calculate_critical_path(self, tasks, dependencies):
        """
        Calculate critical path using Critical Path Method
        tasks: {task_id: {'duration': days, 'dependencies': [task_ids]}}
        dependencies: {task_id: [predecessor_task_ids]}
        """
        print("🔧 Calculating Critical Path...")
        
        # Step 1: Forward Pass (Early Start/Early Finish)
        early_start = {}
        early_finish = {}
        
        # Initialize with tasks that have no dependencies
        for task_id, task_data in tasks.items():
            if not task_data.get('dependencies', []):
                early_start[task_id] = 0
                early_finish[task_id] = early_start[task_id] + task_data['duration']
        
        # Process remaining tasks in dependency order
        processed = set(early_start.keys())
        while len(processed) < len(tasks):
            for task_id, task_data in tasks.items():
                if task_id in processed:
                    continue
                
                # Check if all dependencies are processed
                deps = task_data.get('dependencies', [])
                if all(dep in processed for dep in deps):
                    # ES = max(EF of all predecessors)
                    if deps:
                        early_start[task_id] = max(early_finish[dep] for dep in deps)
                    else:
                        early_start[task_id] = 0
                    
                    early_finish[task_id] = early_start[task_id] + task_data['duration']
                    processed.add(task_id)
        
        # Step 2: Backward Pass (Late Start/Late Finish)
        project_duration = max(early_finish.values())
        late_finish = {}
        late_start = {}
        
        # Initialize final tasks
        for task_id in tasks:
            if not any(task_id in tasks[other_id].get('dependencies', []) for other_id in tasks):
                late_finish[task_id] = project_duration
                late_start[task_id] = late_finish[task_id] - tasks[task_id]['duration']
        
        # Process backwards
        processed = set(late_finish.keys())
        while len(processed) < len(tasks):
            for task_id in tasks:
                if task_id in processed:
                    continue
                
                # Find successors (tasks that have this task as dependency)
                successors = [other_id for other_id in tasks 
                            if task_id in tasks[other_id].get('dependencies', [])]
                
                if all(succ in processed for succ in successors):
                    if successors:
                        late_finish[task_id] = min(late_start[succ] for succ in successors)
                    else:
                        late_finish[task_id] = project_duration
                    
                    late_start[task_id] = late_finish[task_id] - tasks[task_id]['duration']
                    processed.add(task_id)
        
        # Step 3: Calculate Float and Identify Critical Path
        total_float = {}
        critical_path = []
        
        for task_id in tasks:
            total_float[task_id] = late_start[task_id] - early_start[task_id]
            if total_float[task_id] == 0:
                critical_path.append(task_id)
        
        # Sort critical path by early start
        critical_path.sort(key=lambda x: early_start[x])
        
        # Store schedule data
        self.schedule_data = {
            'early_start': early_start,
            'early_finish': early_finish,
            'late_start': late_start,
            'late_finish': late_finish,
            'total_float': total_float
        }
        
        result = {
            'critical_path': critical_path,
            'duration': project_duration,
            'schedule': self.schedule_data,
            'tasks_analyzed': len(tasks)
        }
        
        print(f"✅ Critical Path Analysis Complete!")
        print(f"📅 Project Duration: {project_duration} days")
        print(f"🛣️  Critical Path: {' → '.join(critical_path)}")
        
        return result
    
    def calculate_float(self, tasks):
        """Calculate float for all tasks"""
        if not self.schedule_data:
            return {"error": "Run calculate_critical_path first"}
        
        float_analysis = {}
        for task_id in tasks:
            float_analysis[task_id] = {
                'total_float': self.schedule_data['total_float'][task_id],
                'early_start': self.schedule_data['early_start'][task_id],
                'early_finish': self.schedule_data['early_finish'][task_id],
                'late_start': self.schedule_data['late_start'][task_id],
                'late_finish': self.schedule_data['late_finish'][task_id]
            }
        
        return float_analysis
    
    def get_task_schedule(self, task_id):
        """Get detailed schedule for a specific task"""
        if not self.schedule_data:
            return {"error": "No schedule data available"}
        
        if task_id not in self.schedule_data['early_start']:
            return {"error": f"Task {task_id} not found"}
        
        return {
            'task_id': task_id,
            'early_start': self.schedule_data['early_start'][task_id],
            'early_finish': self.schedule_data['early_finish'][task_id],
            'late_start': self.schedule_data['late_start'][task_id],
            'late_finish': self.schedule_data['late_finish'][task_id],
            'total_float': self.schedule_data['total_float'][task_id],
            'is_critical': self.schedule_data['total_float'][task_id] == 0
        }

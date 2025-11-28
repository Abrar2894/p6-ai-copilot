"""
P6 AI Co-Pilot Web Interface
Upload documents through a browser and generate projects
"""
from flask import Flask, render_template, request, redirect, url_for, send_file
import os
import sys
from main_enhanced import ProfessionalP6AICoPilot

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    """Main page"""
    return '''
    <!DOCTYPE html>
    <html>
    <head>
        <title>P6 AI Co-Pilot</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; }
            .container { max-width: 800px; margin: 0 auto; }
            .upload-box { border: 2px dashed #ccc; padding: 40px; text-align: center; margin: 20px 0; }
            .btn { background: #007cba; color: white; padding: 15px 30px; border: none; border-radius: 5px; cursor: pointer; font-size: 16px; }
            .btn:hover { background: #005a87; }
            .file-list { margin: 20px 0; }
            .success { color: green; font-weight: bold; }
            .error { color: red; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🚀 P6 AI Co-Pilot</h1>
            <p>Upload project documents and generate complete Primavera P6 projects automatically!</p>
            
            <form action="/upload" method="post" enctype="multipart/form-data">
                <div class="upload-box">
                    <h3>📄 Upload Project Documents</h3>
                    <p>Supported formats: PDF, Excel, Text files</p>
                    <input type="file" name="files" multiple accept=".pdf,.xlsx,.xls,.txt">
                    <br><br>
                    <input type="text" name="project_name" placeholder="Project Name (optional)" style="padding: 10px; width: 300px;">
                    <br><br>
                    <input type="submit" value="Generate P6 Project" class="btn">
                </div>
            </form>
            
            <div class="file-list">
                <h3>Recently Generated Projects:</h3>
                <ul>
                    <!-- Will be populated by JavaScript -->
                </ul>
            </div>
        </div>
        
        <script>
            // Simple file list display
            function updateFileList() {
                fetch('/api/files')
                    .then(response => response.json())
                    .then(files => {
                        const list = document.querySelector('.file-list ul');
                        list.innerHTML = files.map(file => 
                            `<li><a href="/download/${file}" target="_blank">${file}</a></li>`
                        ).join('');
                    });
            }
            
            // Update file list on page load
            updateFileList();
        </script>
    </body>
    </html>
    '''

@app.route('/upload', methods=['POST'])
def upload_files():
    """Handle file upload and project generation"""
    if 'files' not in request.files:
        return redirect('/?error=No files selected')
    
    files = request.files.getlist('files')
    project_name = request.form.get('project_name', 'AI Generated Project')
    
    if not files or all(file.filename == '' for file in files):
        return redirect('/?error=No files selected')
    
    saved_files = []
    for file in files:
        if file.filename:
            file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(file_path)
            saved_files.append(file_path)
    
    try:
        # Generate project using our AI co-pilot
        copilot = ProfessionalP6AICoPilot()
        result = copilot.process_complete_project(saved_files, project_name)
        
        if result['success']:
            outputs = result['outputs']
            return f'''
            <div class="container">
                <h1 class="success">✅ Project Generated Successfully!</h1>
                <h2>Project: {result['project_data']['project_info']['name']}</h2>
                
                <h3>📁 Generated Files:</h3>
                <ul>
                    <li><a href="/download/{outputs['excel_report']}" target="_blank">Excel Report</a></li>
                    <li><a href="/download/{outputs['xer_file']}" target="_blank">P6 XER File</a></li>
                    {''.join(f'<li><a href="/download/{chart}" target="_blank">{chart_type} Chart</a></li>' 
                            for chart_type, chart in outputs.get('charts', {}).items() if chart)}
                </ul>
                
                <h3>📊 Project Summary:</h3>
                <p>Activities: {result['project_data']['total_activities']}</p>
                <p>Duration: {result['project_data']['total_duration']} days</p>
                <p>Total Cost: ${result['project_data']['total_cost']:,}</p>
                
                <br>
                <a href="/" class="btn">Generate Another Project</a>
            </div>
            '''
        else:
            return redirect('/?error=Project generation failed')
    
    except Exception as e:
        return redirect(f'/?error={str(e)}')

@app.route('/download/<filename>')
def download_file(filename):
    """Download generated files"""
    return send_file(filename, as_attachment=True)

@app.route('/api/files')
def list_files():
    """API endpoint to list generated files"""
    files = []
    for ext in ['*.xlsx', '*.xer', '*.png']:
        files.extend([f for f in os.listdir('.') if f.endswith(ext.replace('*.', ''))])
    return {'files': files}

if __name__ == '__main__':
    print("🌐 Starting P6 AI Co-Pilot Web Interface...")
    print("📧 Access at: http://localhost:5000")
    app.run(debug=True, host='0.0.0.0', port=5000)

"""Web路由"""

import json
import random
import os
import uuid
from flask import Flask, render_template, request, jsonify, session, send_file
from teaching_system.agents import AgentCoordinator
import pandas as pd

coordinator = AgentCoordinator()

UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'uploads')
AUDIO_OUTPUT_FOLDER = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'audio_output')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(AUDIO_OUTPUT_FOLDER, exist_ok=True)


def register_routes(app: Flask):
    """注册路由"""
    
    @app.route('/')
    def index():
        return render_template('index.html')
    
    @app.route('/radio')
    def radio():
        return render_template('radio.html')
    
    @app.route('/api/student/register', methods=['POST'])
    def register_student():
        data = request.json
        student = coordinator.register_student(
            student_id=data['student_id'],
            name=data['name'],
            group=data['group'],
            class_id=data['class_id']
        )
        return jsonify({"status": "success", "student_id": student.id})
    
    @app.route('/api/students/import', methods=['POST'])
    def import_students():
        try:
            filepath = 'D:/多智能体协同教学平台/汕头市第二中学初中部名单.xlsx'
            xlsx = pd.ExcelFile(filepath)
            
            total_imported = 0
            all_students = []
            
            for sheet in xlsx.sheet_names:
                if sheet in ['七年级', '八年级']:
                    df = pd.read_excel(xlsx, sheet_name=sheet)
                    for _, row in df.iterrows():
                        student_id = str(row['准考证号'])
                        name = str(row['姓名'])
                        class_id = str(row['班级'])
                        
                        group = random.choice(['experiment', 'control'])
                        
                        coordinator.register_student(
                            student_id=student_id,
                            name=name,
                            group=group,
                            class_id=class_id
                        )
                        all_students.append({
                            'student_id': student_id,
                            'name': name,
                            'class_id': class_id,
                            'group': group
                        })
                        total_imported += 1
            
            return jsonify({
                "status": "success",
                "total_imported": total_imported,
                "experiment_count": len([s for s in all_students if s['group'] == 'experiment']),
                "control_count": len([s for s in all_students if s['group'] == 'control']),
                "sample": all_students[:10]
            })
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})
    
    @app.route('/api/session/start', methods=['POST'])
    def start_session():
        data = request.json
        session_obj = coordinator.start_session(data['student_id'])
        return jsonify({"status": "success", "session_id": session_obj.session_id})
    
    @app.route('/api/session/end', methods=['POST'])
    def end_session():
        summary = coordinator.end_session()
        return jsonify(summary)
    
    @app.route('/api/dictation', methods=['POST'])
    def process_dictation():
        data = request.json
        result = coordinator.process_dictation(
            audio_text=data['recognized_text'],
            reference_text=data['reference_text']
        )
        return jsonify(result)
    
    @app.route('/api/speaking/scenarios', methods=['GET'])
    def get_scenarios():
        scenarios = coordinator.speaking_agent.get_scenarios()
        return jsonify([
            {"id": s.id, "title": s.title, "description": s.description, "difficulty": s.difficulty}
            for s in scenarios
        ])
    
    @app.route('/api/speaking', methods=['POST'])
    def process_speaking():
        data = request.json
        result = coordinator.process_speaking(
            scenario_id=data['scenario_id'],
            audio_text=data['text']
        )
        return jsonify(result)
    
    @app.route('/api/reading/videos', methods=['GET'])
    def get_videos():
        level = request.args.get('level', '')
        videos = coordinator.reading_agent.get_videos(level=level)
        return jsonify([
            {"id": v.id, "title": v.title, "description": v.description, 
             "duration": v.duration, "topics": v.topics, "transcript": v.transcript,
             "video_url": v.video_url}
            for v in videos
        ])
    
    @app.route('/api/reading/start', methods=['POST'])
    def start_watching():
        data = request.json
        video = coordinator.reading_agent.start_watching(data['video_id'])
        return jsonify({"status": "success", "video": {
            "id": video.id, "title": video.title, "transcript": video.transcript
        }})
    
    @app.route('/api/reading/retelling', methods=['POST'])
    def process_retelling():
        data = request.json
        result = coordinator.process_reading(
            video_id=data['video_id'],
            retelling=data['retelling']
        )
        return jsonify(result)
    
    @app.route('/api/reading/discussion', methods=['POST'])
    def post_discussion():
        data = request.json
        coordinator.reading_agent.post_message(
            video_id=data['video_id'],
            user_id=data['user_id'],
            username=data['username'],
            content=data['content']
        )
        return jsonify({"status": "success"})
    
    @app.route('/api/reading/discussion/<video_id>', methods=['GET'])
    def get_discussion(video_id):
        messages = coordinator.reading_agent.get_discussion(video_id)
        return jsonify([
            {"username": m.username, "content": m.content, "timestamp": m.timestamp, "likes": m.likes}
            for m in messages
        ])
    
    @app.route('/api/writing', methods=['POST'])
    def process_writing():
        data = request.json
        result = coordinator.process_writing(
            essay=data['essay'],
            generate_revision=data.get('generate_revision', False)
        )
        return jsonify(result)
    
    @app.route('/api/test/record', methods=['POST'])
    def record_test():
        data = request.json
        test = coordinator.record_test(
            student_id=data['student_id'],
            test_type=data['test_type'],
            scores=data['scores']
        )
        return jsonify({"status": "success", "test_id": test.test_type})
    
    @app.route('/api/questionnaire', methods=['POST'])
    def record_questionnaire():
        data = request.json
        questionnaire = coordinator.record_questionnaire(
            student_id=data['student_id'],
            responses=data['responses']
        )
        return jsonify({"status": "success"})
    
    @app.route('/api/progress/<student_id>', methods=['GET'])
    def get_progress(student_id):
        progress = coordinator.get_student_progress(student_id)
        return jsonify(progress)
    
    @app.route('/api/export', methods=['POST'])
    def export_data():
        data = request.json
        export_type = data.get('type', 'research')
        
        if export_type == 'spss':
            coordinator.generate_spss_data('spss_data.json')
            filepath = 'spss_data.json'
        else:
            coordinator.export_research_data('research_data.json')
            filepath = 'research_data.json'
        
        return jsonify({"status": "success", "filepath": filepath})
    
    @app.route('/api/audio/upload', methods=['POST'])
    def upload_audio():
        try:
            if 'file' not in request.files:
                return jsonify({"status": "error", "message": "没有文件"})
            
            file = request.files['file']
            if file.filename == '':
                return jsonify({"status": "error", "message": "未选择文件"})
            
            file_ext = os.path.splitext(file.filename)[1].lower()
            if file_ext not in ['.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac']:
                return jsonify({"status": "error", "message": "不支持的音频格式"})
            
            filename = f"{uuid.uuid4()}{file_ext}"
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)
            
            return jsonify({
                "status": "success",
                "filename": filename,
                "filepath": filepath,
                "size": os.path.getsize(filepath)
            })
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})
    
    @app.route('/api/audio/asr', methods=['POST'])
    def audio_to_text():
        try:
            data = request.json
            filepath = data.get('filepath')
            
            if not filepath or not os.path.exists(filepath):
                return jsonify({"status": "error", "message": "文件不存在"})
            
            text = coordinator.process_audio_to_text(filepath)
            
            return jsonify({
                "status": "success",
                "text": text,
                "filepath": filepath
            })
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})
    
    @app.route('/api/audio/tts', methods=['POST'])
    def text_to_audio():
        try:
            data = request.json
            text = data.get('text', '')
            voice_type = data.get('voice_type', 'female_gentle')
            speed = data.get('speed', 1.0)
            pitch = data.get('pitch', 1.0)
            
            if not text:
                return jsonify({"status": "error", "message": "文本不能为空"})
            
            filename = f"tts_{uuid.uuid4()}.mp3"
            output_path = os.path.join(AUDIO_OUTPUT_FOLDER, filename)
            
            result = coordinator.generate_speech(
                text=text,
                voice_type=voice_type,
                speed=speed,
                pitch=pitch,
                output_path=output_path
            )
            
            if result.get('status') == 'success':
                return jsonify({
                    "status": "success",
                    "audio_url": f"/audio/output/{filename}",
                    "filename": filename
                })
            else:
                return jsonify(result)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})
    
    @app.route('/api/audio/voice-clone', methods=['POST'])
    def voice_clone():
        try:
            if 'file' not in request.files:
                return jsonify({"status": "error", "message": "没有音频文件"})
            
            file = request.files['file']
            text = request.form.get('text', '')
            
            if not text:
                return jsonify({"status": "error", "message": "请输入要生成的文本"})
            
            file_ext = os.path.splitext(file.filename)[1].lower()
            source_file = os.path.join(UPLOAD_FOLDER, f"source_{uuid.uuid4()}{file_ext}")
            file.save(source_file)
            
            filename = f"clone_{uuid.uuid4()}.mp3"
            output_path = os.path.join(AUDIO_OUTPUT_FOLDER, filename)
            
            result = coordinator.voice_clone(
                source_audio=source_file,
                text=text,
                output_path=output_path
            )
            
            if result.get('status') == 'success':
                return jsonify({
                    "status": "success",
                    "audio_url": f"/audio/output/{filename}",
                    "filename": filename
                })
            else:
                return jsonify(result)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})
    
    @app.route('/api/audio/broadcast', methods=['POST'])
    def broadcast_content():
        try:
            data = request.json
            content = data.get('content', '')
            voice_type = data.get('voice_type', 'female_gentle')
            broadcast_type = data.get('type', 'news')  # news, story, announcement
            
            if not content:
                return jsonify({"status": "error", "message": "内容不能为空"})
            
            processed_content = coordinator.process_broadcast_content(content, broadcast_type)
            
            filename = f"broadcast_{uuid.uuid4()}.mp3"
            output_path = os.path.join(AUDIO_OUTPUT_FOLDER, filename)
            
            result = coordinator.generate_broadcast(
                content=processed_content,
                voice_type=voice_type,
                broadcast_type=broadcast_type,
                output_path=output_path
            )
            
            if result.get('status') == 'success':
                return jsonify({
                    "status": "success",
                    "audio_url": f"/audio/output/{filename}",
                    "filename": filename,
                    "processed_content": processed_content
                })
            else:
                return jsonify(result)
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})
    
    @app.route('/audio/output/<filename>')
    def serve_audio(filename):
        return send_file(os.path.join(AUDIO_OUTPUT_FOLDER, filename))
    
    @app.route('/audio/uploads/<filename>')
    def serve_uploaded_audio(filename):
        return send_file(os.path.join(UPLOAD_FOLDER, filename))
    
    @app.route('/api/audio/list', methods=['GET'])
    def list_audio_files():
        try:
            files = []
            for f in os.listdir(AUDIO_OUTPUT_FOLDER):
                if f.endswith(('.mp3', '.wav', '.m4a', '.ogg')):
                    filepath = os.path.join(AUDIO_OUTPUT_FOLDER, f)
                    files.append({
                        "filename": f,
                        "url": f"/audio/output/{f}",
                        "size": os.path.getsize(filepath),
                        "created": os.path.getctime(filepath)
                    })
            return jsonify({"status": "success", "files": files})
        except Exception as e:
            return jsonify({"status": "error", "message": str(e)})

"""Vercel 部署入口"""

import os
import uuid
import json

vercel_app = None

def get_app():
    """获取 Flask 应用实例"""
    global vercel_app
    if vercel_app is None:
        from flask import Flask, request, jsonify, render_template, send_file
        template_dir = os.path.join(os.path.dirname(__file__), 'templates')
        app = Flask(__name__, template_folder=template_dir)
        app.secret_key = os.urandom(24)
        
        UPLOAD_FOLDER = '/tmp/uploads'
        AUDIO_OUTPUT_FOLDER = '/tmp/audio_output'
        os.makedirs(UPLOAD_FOLDER, exist_ok=True)
        os.makedirs(AUDIO_OUTPUT_FOLDER, exist_ok=True)
        
        VOICE_TYPES = {
            "female_gentle": "zh-CN-XiaoxiaoNeural",
            "female_young": "zh-CN-XiaoyiNeural",
            "male_warm": "zh-CN-YunxiNeural",
            "male_deep": "zh-CN-YunyangNeural",
        }
        
        BROADCAST_TEMPLATES = {
            "news": {"prefix": "各位听众朋友们，大家好！", "suffix": "感谢您的收听，我们下次节目再见！"},
            "story": {"prefix": "从前有一天，", "suffix": "故事讲完了，祝你有个好梦！"},
            "announcement": {"prefix": "通知通知，", "suffix": "请大家相互转告，谢谢！"}
        }
        
        try:
            import edge_tts
            EDGE_TTS_AVAILABLE = True
        except ImportError:
            EDGE_TTS_AVAILABLE = False
        
        try:
            import whisper
            WHISPER_AVAILABLE = True
        except ImportError:
            WHISPER_AVAILABLE = False
        
        @app.route('/')
        def index():
            return render_template('radio.html')
        
        @app.route('/api/audio/upload', methods=['POST'])
        def upload_audio():
            try:
                if 'file' not in request.files:
                    return jsonify({"status": "error", "message": "没有文件"})
                
                file = request.files['file']
                if file.filename == '':
                    return jsonify({"status": "error", "message": "未选择文件"})
                
                file_ext = os.path.splitext(file.filename)[1].lower()
                allowed_exts = ['.mp3', '.wav', '.m4a', '.ogg', '.flac', '.aac']
                if file_ext not in allowed_exts:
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
                
                if WHISPER_AVAILABLE:
                    model = whisper.load_model("base")
                    result = model.transcribe(filepath, language="zh")
                    text = result["text"]
                else:
                    text = "语音识别功能需要安装 whisper 库"
                
                return jsonify({"status": "success", "text": text, "filepath": filepath})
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
                
                if not EDGE_TTS_AVAILABLE:
                    return jsonify({"status": "error", "message": "TTS服务暂不可用"})
                
                filename = f"tts_{uuid.uuid4()}.mp3"
                output_path = os.path.join(AUDIO_OUTPUT_FOLDER, filename)
                
                import asyncio
                async def generate():
                    voice = VOICE_TYPES.get(voice_type, "zh-CN-XiaoxiaoNeural")
                    communicate = edge_tts.Communicate(text, voice, rate=f"+{int((speed-1)*100)}%", pitch=f"+{int((pitch-1)*10)}%")
                    await communicate.save(output_path)
                
                asyncio.run(generate())
                
                with open(output_path, 'rb') as f:
                    audio_data = f.read()
                
                import base64
                audio_b64 = base64.b64encode(audio_data).decode('utf-8')
                
                return jsonify({
                    "status": "success",
                    "audio_data": audio_b64,
                    "audio_url": f"data:audio/mp3;base64,{audio_b64}",
                    "filename": filename
                })
            except Exception as e:
                return jsonify({"status": "error", "message": str(e)})
        
        @app.route('/api/audio/broadcast', methods=['POST'])
        def broadcast_content():
            try:
                data = request.json
                content = data.get('content', '')
                voice_type = data.get('voice_type', 'female_gentle')
                broadcast_type = data.get('type', 'news')
                
                if not content:
                    return jsonify({"status": "error", "message": "内容不能为空"})
                
                template = BROADCAST_TEMPLATES.get(broadcast_type, BROADCAST_TEMPLATES["news"])
                processed_content = template["prefix"] + content + template["suffix"]
                
                filename = f"broadcast_{uuid.uuid4()}.mp3"
                output_path = os.path.join(AUDIO_OUTPUT_FOLDER, filename)
                
                if not EDGE_TTS_AVAILABLE:
                    return jsonify({"status": "error", "message": "TTS服务暂不可用"})
                
                import asyncio
                async def generate():
                    voice = VOICE_TYPES.get(voice_type, "zh-CN-XiaoxiaoNeural")
                    communicate = edge_tts.Communicate(processed_content, voice)
                    await communicate.save(output_path)
                
                asyncio.run(generate())
                
                with open(output_path, 'rb') as f:
                    audio_data = f.read()
                
                import base64
                audio_b64 = base64.b64encode(audio_data).decode('utf-8')
                
                return jsonify({
                    "status": "success",
                    "audio_data": audio_b64,
                    "audio_url": f"data:audio/mp3;base64,{audio_b64}",
                    "filename": filename,
                    "processed_content": processed_content
                })
            except Exception as e:
                return jsonify({"status": "error", "message": str(e)})
        
        vercel_app = app
    return vercel_app


app = get_app()


def handler(request):
    """Vercel handler"""
    return app(request.environ, app.start_response)

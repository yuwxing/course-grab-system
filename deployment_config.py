import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-change-in-production'
    
    MAX_CONTENT_LENGTH = 50 * 1024 * 1024
    
    UPLOAD_FOLDER = os.environ.get('UPLOAD_FOLDER', 'uploads')
    AUDIO_OUTPUT_FOLDER = os.environ.get('AUDIO_OUTPUT_FOLDER', 'audio_output')
    
    ALLOWED_AUDIO_EXTENSIONS = {'mp3', 'wav', 'm4a', 'ogg', 'flac', 'aac'}
    
    TTS_VOICES = {
        'female_gentle': 'zh-CN-XiaoxiaoNeural',
        'female_young': 'zh-CN-XiaoyiNeural',
        'male_warm': 'zh-CN-YunxiNeural',
        'male_deep': 'zh-CN-YunyangNeural',
    }
    
    BROADCAST_TEMPLATES = {
        'news': {'prefix': '各位听众朋友们，大家好！', 'suffix': '感谢您的收听，我们下次节目再见！'},
        'story': {'prefix': '从前有一天，', 'suffix': '故事讲完了，祝你有个好梦！'},
        'announcement': {'prefix': '通知通知，', 'suffix': '请大家相互转告，谢谢！'}
    }
    
    WHISPER_MODEL = os.environ.get('WHISPER_MODEL', 'base')
    
    MAX_WORKERS = int(os.environ.get('MAX_WORKERS', '4'))
    
    CACHE_TYPE = os.environ.get('CACHE_TYPE', 'simple')
    SESSION_COOKIE_SECURE = True
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'


class ProductionConfig(Config):
    DEBUG = False
    TESTING = False


class DevelopmentConfig(Config):
    DEBUG = True
    TESTING = False


class TestingConfig(Config):
    DEBUG = True
    TESTING = True


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}

"""智能体协调器 - 多智能体协同调度"""

import time
import json
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum

from .dictation_agent import DictationAgent
from .speaking_agent import SpeakingAgent
from .reading_agent import ReadingAgent
from .writing_agent import WritingAgent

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


class AgentType(Enum):
    DICTATION = "dictation"
    SPEAKING = "speaking"
    READING = "reading"
    WRITING = "writing"


@dataclass
class Student:
    """学生信息"""
    id: str
    name: str
    group: str  # experiment or control
    class_id: str
    
    
@dataclass
class LearningSession:
    """学习会话"""
    student_id: str
    session_id: str
    start_time: float
    end_time: Optional[float] = None
    activities: List[Dict] = field(default_factory=list)
    
    def add_activity(self, activity_type: str, agent: str, data: Dict):
        self.activities.append({
            "type": activity_type,
            "agent": agent,
            "data": data,
            "timestamp": time.time()
        })


@dataclass
class TestRecord:
    """测试记录"""
    student_id: str
    test_type: str  # pre_test or post_test
    test_date: str
    scores: Dict[str, float]  # listening, speaking, reading, writing
    total_score: float
    
    
@dataclass
class Questionnaire:
    """问卷记录"""
    student_id: str
    questionnaire_type: str
    submission_date: str
    responses: Dict[str, Any]  # 学习兴趣、满意度、技术接受度等


class AgentCoordinator:
    """多智能体协调器"""
    
    def __init__(self):
        self.dictation_agent = DictationAgent()
        self.speaking_agent = SpeakingAgent()
        self.reading_agent = ReadingAgent()
        self.writing_agent = WritingAgent()
        
        self.students: Dict[str, Student] = {}
        self.sessions: Dict[str, LearningSession] = {}
        self.test_records: List[TestRecord] = []
        self.questionnaires: List[Questionnaire] = []
        
        self.current_student: Optional[Student] = None
        self.current_session: Optional[LearningSession] = None
        
    def register_student(self, student_id: str, name: str, group: str, class_id: str) -> Student:
        """注册学生"""
        student = Student(id=student_id, name=name, group=group, class_id=class_id)
        self.students[student_id] = student
        return student
    
    def start_session(self, student_id: str) -> LearningSession:
        """开始学习会话"""
        if student_id not in self.students:
            raise ValueError(f"Student {student_id} not registered")
            
        self.current_student = self.students[student_id]
        
        session_id = f"session_{student_id}_{int(time.time())}"
        session = LearningSession(
            student_id=student_id,
            session_id=session_id,
            start_time=time.time()
        )
        self.sessions[session_id] = session
        self.current_session = session
        
        return session
    
    def end_session(self) -> Dict[str, Any]:
        """结束学习会话"""
        if not self.current_session:
            return {"error": "No active session"}
            
        self.current_session.end_time = time.time()
        
        summary = {
            "session_id": self.current_session.session_id,
            "student_id": self.current_student.id,
            "duration": self.current_session.end_time - self.current_session.start_time,
            "activities_count": len(self.current_session.activities),
            "activity_breakdown": self._count_activities()
        }
        
        self.current_session = None
        return summary
    
    def _count_activities(self) -> Dict[str, int]:
        """统计活动类型"""
        counts = {}
        for activity in self.current_session.activities:
            agent = activity["agent"]
            counts[agent] = counts.get(agent, 0) + 1
        return counts
    
    def process_dictation(self, audio_text: str, reference_text: str) -> Dict:
        """处理听写任务"""
        result = self.dictation_agent.process_dictation(audio_text, reference_text)
        
        if self.current_session:
            self.current_session.add_activity(
                "dictation", 
                "DictationAgent",
                {"accuracy": result.accuracy_rate, "error_count": len(result.errors)}
            )
        
        return {
            "agent": "DictationAgent",
            "accuracy_rate": result.accuracy_rate,
            "errors": result.errors,
            "corrections": [
                {"position": c.error_position, "explanation": c.explanation}
                for c in result.corrections
            ]
        }
    
    def process_speaking(self, scenario_id: str, audio_text: str) -> Dict:
        """处理口语任务"""
        if not self.speaking_agent.current_scenario:
            self.speaking_agent.start_scenario(scenario_id)
            
        result = self.speaking_agent.process_user_response(audio_text)
        
        if self.current_session:
            self.current_session.add_activity(
                "speaking",
                "SpeakingAgent",
                {"pronunciation_score": result.pronunciation.overall_score}
            )
        
        return {
            "agent": "SpeakingAgent",
            "pronunciation_score": result.pronunciation.overall_score,
            "level": result.pronunciation.level.value,
            "feedback": result.pronunciation.feedback
        }
    
    def process_reading(self, video_id: str, retelling: str) -> Dict:
        """处理阅读任务"""
        if not self.reading_agent.current_video or self.reading_agent.current_video.id != video_id:
            self.reading_agent.start_watching(video_id)
            
        result = self.reading_agent.evaluate_retelling(retelling)
        
        if self.current_session:
            self.current_session.add_activity(
                "reading",
                "ReadingAgent",
                {"retelling_score": result.overall_score}
            )
        
        return {
            "agent": "ReadingAgent",
            "retelling_score": result.overall_score,
            "completeness": result.completeness,
            "accuracy": result.accuracy,
            "feedback": result.feedback
        }
    
    def process_writing(self, essay: str, generate_revision: bool = False) -> Dict:
        """处理写作任务"""
        result = self.writing_agent.evaluate_essay(essay, generate_revision=generate_revision)
        
        if self.current_session:
            self.current_session.add_activity(
                "writing",
                "WritingAgent",
                {"writing_score": result.overall_score}
            )
        
        return {
            "agent": "WritingAgent",
            "overall_score": result.overall_score,
            "level": result.level,
            "structure_score": result.structure.score,
            "language_score": result.language.score,
            "logic_score": result.logic.score,
            "strengths": result.strengths,
            "improvement_areas": result.improvement_areas,
            "revision": result.revised_version
        }
    
    def record_test(self, student_id: str, test_type: str, scores: Dict[str, float]) -> TestRecord:
        """记录测试成绩"""
        test_record = TestRecord(
            student_id=student_id,
            test_type=test_type,
            test_date=time.strftime("%Y-%m-%d"),
            scores=scores,
            total_score=sum(scores.values())
        )
        self.test_records.append(test_record)
        return test_record
    
    def record_questionnaire(self, student_id: str, responses: Dict[str, Any]) -> Questionnaire:
        """记录问卷"""
        questionnaire = Questionnaire(
            student_id=student_id,
            questionnaire_type="learning_survey",
            submission_date=time.strftime("%Y-%m-%d"),
            responses=responses
        )
        self.questionnaires.append(questionnaire)
        return questionnaire
    
    def get_student_progress(self, student_id: str) -> Dict[str, Any]:
        """获取学生学习进度"""
        sessions = [s for s in self.sessions.values() if s.student_id == student_id]
        
        dictation_data = self.dictation_agent.get_session_summary()
        speaking_data = self.speaking_agent.get_dialogue_summary()
        reading_data = self.reading_agent.get_viewing_summary()
        writing_data = self.writing_agent.get_writing_summary()
        
        return {
            "student_id": student_id,
            "total_sessions": len(sessions),
            "dictation": dictation_data,
            "speaking": speaking_data,
            "reading": reading_data,
            "writing": writing_data
        }
    
    def export_research_data(self, filepath: str):
        """导出研究数据"""
        data = {
            "students": [
                {"id": s.id, "name": s.name, "group": s.group, "class_id": s.class_id}
                for s in self.students.values()
            ],
            "sessions": [
                {
                    "session_id": s.session_id,
                    "student_id": s.student_id,
                    "start_time": s.start_time,
                    "end_time": s.end_time,
                    "activities": s.activities
                }
                for s in self.sessions.values()
            ],
            "test_records": [
                {
                    "student_id": t.student_id,
                    "test_type": t.test_type,
                    "test_date": t.test_date,
                    "scores": t.scores,
                    "total_score": t.total_score
                }
                for t in self.test_records
            ],
            "questionnaires": [
                {
                    "student_id": q.student_id,
                    "questionnaire_type": q.questionnaire_type,
                    "submission_date": q.submission_date,
                    "responses": q.responses
                }
                for q in self.questionnaires
            ]
        }
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def generate_spss_data(self, filepath: str):
        """生成SPSS格式数据"""
        spss_data = []
        
        for student in self.students.values():
            student_sessions = [s for s in self.sessions.values() if s.student_id == student.id]
            
            pre_tests = [t for t in self.test_records 
                        if t.student_id == student.id and t.test_type == "pre_test"]
            post_tests = [t for t in self.test_records 
                         if t.student_id == student.id and t.test_type == "post_test"]
            
            questionnaires = [q for q in self.questionnaires 
                            if q.student_id == student.id]
            
            record = {
                "student_id": student.id,
                "name": student.name,
                "group": student.group,
                "class_id": student.class_id,
                "session_count": len(student_sessions),
                
                "pre_listening": pre_tests[0].scores.get("listening", 0) if pre_tests else 0,
                "pre_speaking": pre_tests[0].scores.get("speaking", 0) if pre_tests else 0,
                "pre_reading": pre_tests[0].scores.get("reading", 0) if pre_tests else 0,
                "pre_writing": pre_tests[0].scores.get("writing", 0) if pre_tests else 0,
                "pre_total": pre_tests[0].total_score if pre_tests else 0,
                
                "post_listening": post_tests[0].scores.get("listening", 0) if post_tests else 0,
                "post_speaking": post_tests[0].scores.get("speaking", 0) if post_tests else 0,
                "post_reading": post_tests[0].scores.get("reading", 0) if post_tests else 0,
                "post_writing": post_tests[0].scores.get("writing", 0) if post_tests else 0,
                "post_total": post_tests[0].total_score if post_tests else 0,
            }
            
            if questionnaires:
                q = questionnaires[0].responses
                record["interest"] = q.get("interest", 0)
                record["satisfaction"] = q.get("satisfaction", 0)
                record["tech_acceptance"] = q.get("tech_acceptance", 0)
            
            spss_data.append(record)
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(spss_data, f, ensure_ascii=False, indent=2)
    
    VOICE_TYPES = {
        "female_gentle": "zh-CN-XiaoxiaoNeural",
        "female_young": "zh-CN-XiaoyiNeural",
        "male_warm": "zh-CN-YunxiNeural",
        "male_deep": "zh-CN-YunyangNeural",
    }
    
    BROADCAST_TEMPLATES = {
        "news": {
            "prefix": "各位听众朋友们，大家好！",
            "suffix": "感谢您的收听，我们下次节目再见！"
        },
        "story": {
            "prefix": "从前有一天，",
            "suffix": "故事讲完了，祝你有个好梦！"
        },
        "announcement": {
            "prefix": "通知通知，",
            "suffix": "请大家相互转告，谢谢！"
        }
    }
    
    def process_audio_to_text(self, audio_path: str) -> str:
        """语音转文字 (ASR)"""
        if WHISPER_AVAILABLE:
            try:
                model = whisper.load_model("base")
                result = model.transcribe(audio_path, language="zh")
                return result["text"]
            except Exception as e:
                return f"语音识别失败: {str(e)}"
        else:
            return "语音识别功能需要安装 whisper 库: pip install openai-whisper"
    
    def generate_speech(self, text: str, voice_type: str = "female_gentle", 
                       speed: float = 1.0, pitch: float = 1.0, 
                       output_path: str = None) -> Dict:
        """文字转语音 (TTS)"""
        if not EDGE_TTS_AVAILABLE:
            return {"status": "error", "message": "需要安装 edge-tts 库: pip install edge-tts"}
        
        try:
            voice = self.VOICE_TYPES.get(voice_type, "zh-CN-XiaoxiaoNeural")
            
            async def generate():
                communicate = edge_tts.Communicate(text, voice, rate=f"+{int((speed-1)*100)}%", pitch=f"+{int((pitch-1)*10)}%")
                await communicate.save(output_path)
            
            import asyncio
            asyncio.run(generate())
            
            return {"status": "success", "path": output_path}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def voice_clone(self, source_audio: str, text: str, output_path: str) -> Dict:
        """语音克隆 - 使用参考音频生成新语音"""
        return {
            "status": "error", 
            "message": "语音克隆需要额外的模型支持，请使用标准语音合成功能"
        }
    
    def process_broadcast_content(self, content: str, broadcast_type: str) -> str:
        """处理播报内容 - 添加适当的语气和停顿"""
        template = self.BROADCAST_TEMPLATES.get(broadcast_type, self.BROADCAST_TEMPLATES["news"])
        
        processed = template["prefix"] + content + template["suffix"]
        
        sentences = processed.replace("。", "。|").replace("！", "！|").replace("？", "？|")
        
        return processed
    
    def generate_broadcast(self, content: str, voice_type: str, 
                          broadcast_type: str, output_path: str) -> Dict:
        """生成播报音频"""
        return self.generate_speech(content, voice_type, output_path=output_path)

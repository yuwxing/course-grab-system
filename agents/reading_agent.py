"""阅读视听智能体 - 模拟哔哩哔哩CEFR B2级别短片与复述讨论"""

import time
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class Video:
    """英语短视频"""
    id: str
    title: str
    description: str
    duration: int  # seconds
    cefr_level: str
    topics: List[str]
    video_url: str
    transcript: str
    
    
@dataclass
class RetellingResult:
    """复述结果"""
    completeness: float  # 内容完整性
    accuracy: float     # 内容准确度
    fluency: float      # 表达流利度
    vocabulary_richness: float  # 词汇丰富度
    overall_score: float
    feedback: List[str]
    timestamp: float = field(default_factory=time.time)


@dataclass
class DiscussionMessage:
    """讨论消息"""
    user_id: str
    username: str
    content: str
    timestamp: float = field(default_factory=time.time)
    likes: int = 0


class ReadingAgent:
    """阅读视听智能体 - 模拟哔哩哔哩"""
    
    def __init__(self, model_name: str = "qwen/qwen-2.5-7b-instruct"):
        self.model_name = model_name
        self.name = "ReadingAgent"
        description = "CEFR B2级别英语短片、复述与讨论"
        self.current_video: Optional[Video] = None
        self.video_library: List[Video] = []
        self.viewing_history: List[Dict] = []
        self.retelling_results: List[RetellingResult] = []
        self.discussions: Dict[str, List[DiscussionMessage]] = {}
        
    def get_videos(self, level: str = "", topic: Optional[str] = None) -> List[Video]:
        """获取视频库"""
        if not self.video_library:
            self._init_video_library()
            
        videos = self.video_library
        if level:
            videos = [v for v in videos if v.cefr_level == level]
        if topic:
            videos = [v for v in videos if topic in v.topics]
            
        return videos
    
    def _init_video_library(self):
        """初始化视频库"""
        self.video_library = [
            Video(
                id="v1",
                title="Sleep and Health",
                description="关于睡眠与健康的英语短片",
                duration=180,
                cefr_level="B2",
                topics=["health", "science"],
                video_url="",
                transcript="Sleep is essential for our physical and mental health. Studies show that adults need 7 to 9 hours of sleep per night. During sleep, our brain consolidates memories and repairs cells. Lack of sleep can lead to problems with concentration, mood, and even physical health. Good sleep hygiene includes keeping a regular sleep schedule, avoiding caffeine late in the day, and creating a comfortable sleep environment."
            ),
            Video(
                id="v2",
                title="Climate Change",
                description="关于气候变化的英语短片",
                duration=210,
                cefr_level="B2",
                topics=["environment", "technology"],
                video_url="",
                transcript="Climate change is one of the biggest challenges facing our planet today. However, there are many innovative solutions being developed. Renewable energy sources like solar and wind power are becoming more affordable. Electric vehicles are reducing our dependence on fossil fuels. Governments and businesses around the world are investing in green technologies to create a more sustainable future."
            ),
            Video(
                id="v3",
                title="Artificial Intelligence",
                description="关于人工智能的英语短片",
                duration=195,
                cefr_level="B2",
                topics=["technology", "society"],
                video_url="",
                transcript="Artificial intelligence has transformed many industries, from healthcare to finance. AI can analyze vast amounts of data quickly and accurately. However, it also raises important questions about jobs and privacy. Some experts believe AI will create new opportunities, while others worry about automation replacing human workers in the future."
            ),
            Video(
                id="v4",
                title="Business Culture",
                description="关于商业文化的英语短片",
                duration=240,
                cefr_level="B2",
                topics=["business", "culture"],
                video_url="",
                transcript="In today's globalized world, understanding cultural differences in business is crucial. Different cultures have different communication styles. Some cultures value directness, while others prefer indirect communication. Learning about these differences can help avoid misunderstandings and build better relationships with international clients and colleagues."
            )
        ]
    
    def start_watching(self, video_id: str) -> Video:
        """开始观看"""
        video = next((v for v in self.video_library if v.id == video_id), None)
        if video:
            self.current_video = video
            self.viewing_history.append({
                "video_id": video_id,
                "start_time": time.time(),
                "watched_duration": 0
            })
        return video
    
    def update_progress(self, watched_seconds: int):
        """更新观看进度"""
        if self.viewing_history:
            self.viewing_history[-1]["watched_duration"] = watched_seconds
    
    def finish_watching(self):
        """完成观看"""
        if self.viewing_history and self.current_video:
            self.viewing_history[-1]["end_time"] = time.time()
            self.viewing_history[-1]["completed"] = True
    
    def evaluate_retelling(self, user_retelling: str) -> RetellingResult:
        """评估复述"""
        if not self.current_video:
            return None
            
        transcript = self.current_video.transcript
        transcript_words = set(transcript.lower().split())
        retelling_words = user_retelling.lower().split()
        
        completeness = min(len(retelling_words) / 50 * 100, 100)
        
        matching_words = sum(1 for w in retelling_words if w in transcript_words)
        accuracy = (matching_words / max(len(retelling_words), 1)) * 100
        
        sentence_count = user_retelling.count('.') + user_retelling.count('!') + user_retelling.count('?')
        fluency = min(sentence_count * 15, 100)
        
        unique_words = set(retelling_words)
        vocabulary_richness = (len(unique_words) / max(len(retelling_words), 1)) * 100
        
        overall = (completeness * 0.3 + accuracy * 0.3 + 
                   fluency * 0.2 + vocabulary_richness * 0.2)
        
        feedback = self._generate_retelling_feedback(
            completeness, accuracy, fluency, vocabulary_richness
        )
        
        result = RetellingResult(
            completeness=completeness,
            accuracy=accuracy,
            fluency=fluency,
            vocabulary_richness=vocabulary_richness,
            overall_score=overall,
            feedback=feedback
        )
        
        self.retelling_results.append(result)
        return result
    
    def _generate_retelling_feedback(
        self,
        completeness: float,
        accuracy: float,
        fluency: float,
        vocabulary: float
    ) -> List[str]:
        """生成复述反馈"""
        feedback = []
        
        if completeness < 60:
            feedback.append("内容不够完整，建议涵盖视频的主要信息点")
        elif completeness >= 85:
            feedback.append("内容非常完整，涵盖了视频的主要信息")
            
        if accuracy < 70:
            feedback.append("复述内容与原视频有较多出入，请仔细观看视频")
        elif accuracy >= 85:
            feedback.append("复述内容准确度很高")
            
        if fluency < 60:
            feedback.append("表达不够流利，建议多练习")
        elif fluency >= 80:
            feedback.append("表达流畅自然")
            
        if vocabulary < 50:
            feedback.append("词汇多样性可以提高")
        elif vocabulary >= 70:
            feedback.append("词汇使用丰富多样")
            
        return feedback
    
    def start_discussion(self, video_id: str):
        """开始讨论"""
        if video_id not in self.discussions:
            self.discussions[video_id] = []
    
    def post_message(self, video_id: str, user_id: str, username: str, content: str):
        """发布讨论消息"""
        if video_id not in self.discussions:
            self.discussions[video_id] = []
            
        message = DiscussionMessage(
            user_id=user_id,
            username=username,
            content=content
        )
        self.discussions[video_id].append(message)
        
    def get_discussion(self, video_id: str) -> List[DiscussionMessage]:
        """获取讨论内容"""
        return self.discussions.get(video_id, [])
    
    def get_viewing_summary(self) -> Dict[str, Any]:
        """获取观看总结"""
        total_watched = sum(h.get("watched_duration", 0) for h in self.viewing_history)
        
        return {
            "videos_watched": len(self.viewing_history),
            "total_watch_time": total_watched,
            "retelling_count": len(self.retelling_results),
            "average_retelling_score": (
                sum(r.overall_score for r in self.retelling_results) / 
                max(len(self.retelling_results), 1)
            )
        }
    
    def export_data(self, filepath: str):
        """导出阅读视听数据"""
        data = {
            "agent": self.name,
            "viewing_history": self.viewing_history,
            "retelling_results": [
                {
                    "completeness": r.completeness,
                    "accuracy": r.accuracy,
                    "fluency": r.fluency,
                    "vocabulary_richness": r.vocabulary_richness,
                    "overall_score": r.overall_score,
                    "timestamp": r.timestamp
                }
                for r in self.retelling_results
            ],
            "discussions": {
                k: [{"user": m.username, "content": m.content, "timestamp": m.timestamp}
                    for m in v]
                for k, v in self.discussions.items()
            },
            "summary": self.get_viewing_summary()
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

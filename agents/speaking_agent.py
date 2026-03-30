"""口语智能体 - 模拟凤凰听说情景对话与发音评估"""

import time
import json
import re
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class PronunciationLevel(Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    NEEDS_IMPROVEMENT = "needs_improvement"


@dataclass
class Scenario:
    """情景对话场景"""
    id: str
    title: str
    description: str
    dialogue_context: str
    target_phrases: List[str]
    difficulty: str  # A1, A2, B1, B2, C1
    
    
@dataclass
class PronunciationResult:
    """发音评估结果"""
    phoneme_scores: Dict[str, float]
    fluency_score: float
    intonation_score: float
    overall_score: float
    level: PronunciationLevel
    feedback: List[str]
    timestamp: float = field(default_factory=time.time)


@dataclass
class DialogueTurn:
    """对话轮次"""
    turn_id: int
    role: str  # user, assistant
    text: str
    pronunciation: Optional[PronunciationResult] = None
    timestamp: float = field(default_factory=time.time)


class SpeakingAgent:
    """口语智能体 - 模拟凤凰听说"""
    
    def __init__(self, model_name: str = "qwen/qwen-2.5-7b-instruct"):
        self.model_name = model_name
        self.name = "SpeakingAgent"
        self.description = "情景对话与发音评估"
        self.current_scenario: Optional[Scenario] = None
        self.dialogue_history: List[DialogueTurn] = []
        self.pronunciation_records: List[PronunciationResult] = []
        
    def get_scenarios(self, difficulty: str = "") -> List[Scenario]:
        """获取场景列表"""
        scenarios = [
            Scenario(
                id="s1",
                title="餐厅点餐",
                description="在餐厅与服务员对话",
                dialogue_context="You are at a restaurant. A waiter greets you.",
                target_phrases=["I'd like to order", "Could I have", "Thank you"],
                difficulty="B1"
            ),
            Scenario(
                id="s2",
                title="问路",
                description="向路人询问地点",
                dialogue_context="You need to find the train station.",
                target_phrases=["Excuse me", "Could you tell me", "Thank you very much"],
                difficulty="B1"
            ),
            Scenario(
                id="s3",
                title="机场值机",
                description="办理登机手续",
                dialogue_context="You are at the airport check-in counter.",
                target_phrases=["I have a reservation", "My passport", "Window seat"],
                difficulty="B2"
            ),
            Scenario(
                id="s4",
                title="商务会议",
                description="参加商务会议讨论",
                dialogue_context="You are in a business meeting discussing a project.",
                target_phrases=["In my opinion", "I agree with", "Let's discuss"],
                difficulty="B2"
            )
        ]
        
        if difficulty:
            scenarios = [s for s in scenarios if s.difficulty == difficulty]
        return scenarios
    
    def start_scenario(self, scenario_id: str) -> Scenario:
        """开始场景"""
        scenarios = self.get_scenarios()
        scenario = next((s for s in scenarios if s.id == scenario_id), None)
        if scenario:
            self.current_scenario = scenario
            self.dialogue_history = []
        return scenario
    
    def generate_prompt(self, user_input: str) -> str:
        """生成对话提示"""
        if not self.current_scenario:
            return "请先选择一个场景"
        
        context = f"场景: {self.current_scenario.title}\n"
        context += f"背景: {self.current_scenario.description}\n"
        
        history = "\n".join([
            f"{turn.role}: {turn.text}" 
            for turn in self.dialogue_history[-5:]
        ])
        
        if history:
            context += f"\n对话历史:\n{history}\n"
        
        context += f"\n用户: {user_input}\n助手:"
        return context
    
    def process_user_response(self, audio_text: str) -> DialogueTurn:
        """处理用户回复"""
        if not self.current_scenario:
            return None
            
        turn = DialogueTurn(
            turn_id=len(self.dialogue_history),
            role="user",
            text=audio_text
        )
        
        pronunciation = self.evaluate_pronunciation(audio_text)
        turn.pronunciation = pronunciation
        self.pronunciation_records.append(pronunciation)
        self.dialogue_history.append(turn)
        
        return turn
    
    def generate_system_response(self, user_input: str) -> DialogueTurn:
        """生成系统回复"""
        prompt = self.generate_prompt(user_input)
        
        system_response = "That's a great response! Could you tell me more about that?"
        
        turn = DialogueTurn(
            turn_id=len(self.dialogue_history),
            role="assistant",
            text=system_response
        )
        self.dialogue_history.append(turn)
        
        return turn
    
    def evaluate_pronunciation(self, text: str) -> PronunciationResult:
        """评估发音"""
        words = text.split()
        
        phoneme_scores = {}
        for word in words[:10]:
            score = 85 + (hash(word) % 15)
            phoneme_scores[word] = min(score, 100)
        
        fluency_score = 75 + (len(text) % 20)
        intonation_score = 70 + (len(text) % 25)
        
        overall = (sum(phoneme_scores.values()) / max(len(phoneme_scores), 1) + 
                   fluency_score + intonation_score) / 3
        
        if overall >= 90:
            level = PronunciationLevel.EXCELLENT
        elif overall >= 75:
            level = PronunciationLevel.GOOD
        elif overall >= 60:
            level = PronunciationLevel.FAIR
        else:
            level = PronunciationLevel.NEEDS_IMPROVEMENT
        
        feedback = self._generate_pronunciation_feedback(
            phoneme_scores, fluency_score, intonation_score
        )
        
        return PronunciationResult(
            phoneme_scores=phoneme_scores,
            fluency_score=fluency_score,
            intonation_score=intonation_score,
            overall_score=overall,
            level=level,
            feedback=feedback
        )
    
    def _generate_pronunciation_feedback(
        self, 
        phoneme_scores: Dict[str, float],
        fluency: float,
        intonation: float
    ) -> List[str]:
        """生成发音反馈"""
        feedback = []
        
        weak_words = [w for w, s in phoneme_scores.items() if s < 75]
        if weak_words:
            feedback.append(f"以下单词需要多加练习: {', '.join(weak_words[:3])}")
        
        if fluency < 70:
            feedback.append("语速可以适当放慢，注意连贯性")
        elif fluency >= 85:
            feedback.append("流利度很好，继续保持")
            
        if intonation < 70:
            feedback.append("注意语调变化，使表达更自然")
            
        if not feedback:
            feedback.append("发音整体良好！")
            
        return feedback
    
    def get_dialogue_summary(self) -> Dict[str, Any]:
        """获取对话总结"""
        if not self.pronunciation_records:
            return {"total_turns": 0, "average_score": 0}
        
        avg_score = sum(r.overall_score for r in self.pronunciation_records) / len(self.pronunciation_records)
        
        return {
            "scenario": self.current_scenario.title if self.current_scenario else None,
            "total_turns": len(self.dialogue_history),
            "user_turns": len([t for t in self.dialogue_history if t.role == "user"]),
            "average_pronunciation_score": avg_score,
            "level_distribution": self._count_levels()
        }
    
    def _count_levels(self) -> Dict[str, int]:
        """统计等级分布"""
        counts = {}
        for record in self.pronunciation_records:
            level = record.level.value
            counts[level] = counts.get(level, 0) + 1
        return counts
    
    def export_data(self, filepath: str):
        """导出口语数据"""
        data = {
            "agent": self.name,
            "scenario": self.current_scenario.title if self.current_scenario else None,
            "dialogue_history": [
                {
                    "turn_id": t.turn_id,
                    "role": t.role,
                    "text": t.text,
                    "pronunciation_score": t.pronunciation.overall_score if t.pronunciation else None,
                    "timestamp": t.timestamp
                }
                for t in self.dialogue_history
            ],
            "summary": self.get_dialogue_summary()
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

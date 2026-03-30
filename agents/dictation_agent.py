"""听写智能体 - 模拟科大讯飞实时转写与纠错功能"""

import re
import time
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field


@dataclass
class DictationResult:
    """听写结果"""
    original_text: str
    recognized_text: str
    errors: List[Dict[str, Any]]
    corrections: List[Dict[str, Any]]
    timestamp: float = field(default_factory=time.time)
    accuracy_rate: float = 0.0
    
    def __post_init__(self):
        if self.original_text and self.recognized_text:
            original_words = self.original_text.split()
            recognized_words = self.recognized_text.split()
            correct = sum(1 for o, r in zip(original_words, recognized_words) if o == r)
            total = max(len(original_words), len(recognized_words))
            self.accuracy_rate = (correct / total * 100) if total > 0 else 0.0


@dataclass
class Correction:
    """纠错详情"""
    error_position: int
    error_text: str
    correct_text: str
    error_type: str  # spelling, grammar, punctuation
    explanation: str


class DictationAgent:
    """听写智能体 - 模拟科大讯飞实时转写"""
    
    def __init__(self, model_name: str = "qwen/qwen-2.5-7b-instruct"):
        self.model_name = model_name
        self.name = "DictationAgent"
        self.description = "实时语音转写与即时纠错"
        self.session_history: List[DictationResult] = []
        
    def recognize_speech(self, audio_data: bytes) -> str:
        """模拟语音识别"""
        # 实际应用中这里会调用科大讯飞API
        # 这里模拟返回识别文本
        return ""
    
    def process_dictation(self, audio_text: str, reference_text: str) -> DictationResult:
        """处理听写任务"""
        errors = self._find_errors(reference_text, audio_text)
        corrections = self._generate_corrections(errors, reference_text)
        
        result = DictationResult(
            original_text=reference_text,
            recognized_text=audio_text,
            errors=errors,
            corrections=corrections
        )
        
        self.session_history.append(result)
        return result
    
    def _find_errors(self, reference: str, recognized: str) -> List[Dict[str, Any]]:
        """找出错误"""
        errors = []
        ref_words = reference.split()
        rec_words = recognized.split()
        
        for i, (ref, rec) in enumerate(zip(ref_words, rec_words)):
            if ref != rec:
                errors.append({
                    "position": i,
                    "expected": ref,
                    "got": rec,
                    "type": "spelling" if len(ref) == len(rec) else "omission"
                })
        
        if len(rec_words) > len(ref_words):
            for i in range(len(ref_words), len(rec_words)):
                errors.append({
                    "position": i,
                    "expected": "",
                    "got": rec_words[i],
                    "type": "addition"
                })
                
        return errors
    
    def _generate_corrections(self, errors: List[Dict], reference: str) -> List[Correction]:
        """生成纠错建议"""
        corrections = []
        for error in errors:
            correction = Correction(
                error_position=error["position"],
                error_text=error["got"],
                correct_text=error["expected"],
                error_type=error["type"],
                explanation=self._get_explanation(error["type"])
            )
            corrections.append(correction)
        return corrections
    
    def _get_explanation(self, error_type: str) -> str:
        """获取错误类型说明"""
        explanations = {
            "spelling": "拼写错误，注意单词的正确拼写",
            "omission": "漏词错误，请注意完整听取",
            "addition": "多余词汇，仔细辨别正确内容"
        }
        return explanations.get(error_type, "请注意")
    
    def get_real_time_feedback(self, current_text: str, reference: str) -> Dict[str, Any]:
        """实时反馈"""
        words = current_text.split()
        ref_words = reference.split()
        
        if not words:
            return {"status": "waiting", "message": "等待输入..."}
        
        if words == ref_words[:len(words)]:
            return {"status": "correct", "message": "正确", "progress": len(words) / len(ref_words)}
        
        last_word = words[-1]
        expected = ref_words[len(words) - 1] if len(words) <= len(ref_words) else ""
        
        return {
            "status": "error",
            "message": f"最后一个单词可能有误: 听到'{last_word}'",
            "hint": f"注意听: {expected}" if expected else ""
        }
    
    def get_session_summary(self) -> Dict[str, Any]:
        """获取会话总结"""
        if not self.session_history:
            return {"total_exercises": 0, "average_accuracy": 0}
        
        total_accuracy = sum(r.accuracy_rate for r in self.session_history)
        total_errors = sum(len(r.errors) for r in self.session_history)
        
        return {
            "total_exercises": len(self.session_history),
            "average_accuracy": total_accuracy / len(self.session_history),
            "total_errors": total_errors,
            "error_types": self._count_error_types()
        }
    
    def _count_error_types(self) -> Dict[str, int]:
        """统计错误类型"""
        type_counts = {}
        for result in self.session_history:
            for error in result.errors:
                t = error.get("type", "unknown")
                type_counts[t] = type_counts.get(t, 0) + 1
        return type_counts
    
    def export_data(self, filepath: str):
        """导出听写数据"""
        data = {
            "agent": self.name,
            "session_history": [
                {
                    "timestamp": r.timestamp,
                    "original_text": r.original_text,
                    "recognized_text": r.recognized_text,
                    "accuracy_rate": r.accuracy_rate,
                    "errors": r.errors
                }
                for r in self.session_history
            ],
            "summary": self.get_session_summary()
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

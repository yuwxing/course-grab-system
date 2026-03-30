"""写作辅导智能体 - 模拟豆包AI结构语言逻辑三维点评"""

import time
import json
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, field
from enum import Enum


class WritingType(Enum):
    ESSAY = "essay"
    LETTER = "letter"
    REPORT = "report"
    EMAIL = "email"
    STORY = "story"


@dataclass
class StructureFeedback:
    """结构反馈"""
    score: float
    issues: List[str]
    suggestions: List[str]
    paragraph_count: int
    has_introduction: bool
    has_body: bool
    has_conclusion: bool
    
    
@dataclass
class LanguageFeedback:
    """语言反馈"""
    score: float
    grammar_issues: List[Dict]
    vocabulary_suggestions: List[Dict]
    sentence_variety: float
    word_count: int
    unique_words: int
    
    
@dataclass
class LogicFeedback:
    """逻辑反馈"""
    score: float
    coherence_score: float
    cohesion_score: float
    argument_clarity: float
    issues: List[str]
    suggestions: List[str]
    
    
@dataclass
class WritingEvaluation:
    """写作评估结果"""
    structure: StructureFeedback
    language: LanguageFeedback
    logic: LogicFeedback
    overall_score: float
    level: str
    strengths: List[str]
    improvement_areas: List[str]
    revised_version: Optional[str] = None
    timestamp: float = field(default_factory=time.time)


class WritingAgent:
    """写作辅导智能体 - 模拟豆包AI"""
    
    def __init__(self, model_name: str = "qwen/qwen-2.5-7b-instruct"):
        self.model_name = model_name
        self.name = "WritingAgent"
        description = "结构、语言、逻辑三维点评与修改建议"
        self.evaluation_history: List[WritingEvaluation] = []
        self.current_essay: Optional[str] = None
        
    def evaluate_essay(
        self, 
        essay: str, 
        writing_type: WritingType = WritingType.ESSAY,
        generate_revision: bool = False
    ) -> WritingEvaluation:
        """评价作文"""
        self.current_essay = essay
        
        structure = self._evaluate_structure(essay)
        language = self._evaluate_language(essay)
        logic = self._evaluate_logic(essay)
        
        overall = (structure.score * 0.3 + 
                   language.score * 0.35 + 
                   logic.score * 0.35)
        
        if overall >= 90:
            level = "A"
        elif overall >= 80:
            level = "B"
        elif overall >= 70:
            level = "C"
        elif overall >= 60:
            level = "D"
        else:
            level = "E"
        
        strengths = self._identify_strengths(structure, language, logic)
        improvement = self._identify_improvement_areas(structure, language, logic)
        
        revised = None
        if generate_revision:
            revised = self._generate_revision(essay, structure, language, logic)
        
        evaluation = WritingEvaluation(
            structure=structure,
            language=language,
            logic=logic,
            overall_score=overall,
            level=level,
            strengths=strengths,
            improvement_areas=improvement,
            revised_version=revised
        )
        
        self.evaluation_history.append(evaluation)
        return evaluation
    
    def _evaluate_structure(self, essay: str) -> StructureFeedback:
        """评估结构"""
        paragraphs = [p.strip() for p in essay.split('\n\n') if p.strip()]
        paragraph_count = len(paragraphs)
        
        has_intro = any(keyword in paragraphs[0].lower() 
                       for keyword in ['introduction', 'today', 'essay', 'topic']) if paragraphs else False
        has_body = paragraph_count >= 2
        has_conclusion = any(keyword in paragraphs[-1].lower() 
                           for keyword in ['conclusion', 'finally', 'in summary', 'to conclude']) if paragraphs else False
        
        structure_score = 60
        if has_intro:
            structure_score += 10
        if has_body:
            structure_score += 15
        if has_conclusion:
            structure_score += 10
        if 3 <= paragraph_count <= 5:
            structure_score += 5
            
        issues = []
        suggestions = []
        
        if not has_intro:
            issues.append("缺少引言段")
            suggestions.append("添加引言段介绍主题")
        if not has_body:
            issues.append("缺少正文段")
            suggestions.append("添加正文段展开论述")
        if not has_conclusion:
            issues.append("缺少结论段")
            suggestions.append("添加结论段总结观点")
        if paragraph_count < 3:
            issues.append("段落数量不足")
            suggestions.append("建议增加段落使结构更清晰")
            
        return StructureFeedback(
            score=structure_score,
            issues=issues,
            suggestions=suggestions,
            paragraph_count=paragraph_count,
            has_introduction=has_intro,
            has_body=has_body,
            has_conclusion=has_conclusion
        )
    
    def _evaluate_language(self, essay: str) -> LanguageFeedback:
        """评估语言"""
        words = essay.split()
        word_count = len(words)
        unique_words = len(set(words))
        
        grammar_issues = []
        if 'is are' in essay.lower():
            grammar_issues.append({"type": "主谓一致", "location": "请检查主谓搭配"})
        if 'he she' in essay.lower():
            grammar_issues.append({"type": "代词错误", "location": "请检查代词使用"})
            
        vocabulary_suggestions = []
        simple_words = ['good', 'bad', 'nice', 'big', 'small']
        for word in simple_words:
            if word in essay.lower():
                vocabulary_suggestions.append({
                    "word": word,
                    "suggestion": "使用更丰富的词汇"
                })
        
        sentence_count = essay.count('.') + essay.count('!') + essay.count('?')
        sentence_variety = min((sentence_count / max(word_count, 1)) * 100, 100)
        
        language_score = 70
        if word_count >= 150:
            language_score += 10
        if len(grammar_issues) == 0:
            language_score += 10
        if sentence_variety >= 20:
            language_score += 10
            
        return LanguageFeedback(
            score=language_score,
            grammar_issues=grammar_issues,
            vocabulary_suggestions=vocabulary_suggestions,
            sentence_variety=sentence_variety,
            word_count=word_count,
            unique_words=unique_words
        )
    
    def _evaluate_logic(self, essay: str) -> LogicFeedback:
        """评估逻辑"""
        coherence_score = 75
        cohesion_score = 70
        argument_clarity = 75
        
        issues = []
        suggestions = []
        
        transition_words = ['however', 'therefore', 'furthermore', 'moreover', 'additionally']
        has_transitions = any(word in essay.lower() for word in transition_words)
        
        if not has_transitions:
            issues.append("缺少过渡词")
            suggestions.append("使用however, therefore等过渡词增强连贯性")
            
        paragraphs = [p.strip() for p in essay.split('\n\n') if p.strip()]
        if len(paragraphs) > 1:
            coherence_score += 10
            
        logic_score = (coherence_score + cohesion_score + argument_clarity) / 3
        
        return LogicFeedback(
            score=logic_score,
            coherence_score=coherence_score,
            cohesion_score=cohesion_score,
            argument_clarity=argument_clarity,
            issues=issues,
            suggestions=suggestions
        )
    
    def _identify_strengths(
        self, 
        structure: StructureFeedback,
        language: LanguageFeedback,
        logic: LogicFeedback
    ) -> List[str]:
        """识别优点"""
        strengths = []
        
        if structure.score >= 80:
            strengths.append("文章结构清晰完整")
        if language.score >= 80:
            strengths.append("语言表达流畅")
        if logic.score >= 80:
            strengths.append("逻辑连贯性强")
        if language.sentence_variety >= 30:
            strengths.append("句式多样")
        if language.unique_words / max(language.word_count, 1) >= 0.5:
            strengths.append("词汇丰富")
            
        if not strengths:
            strengths.append("完成了写作任务")
            
        return strengths
    
    def _identify_improvement_areas(
        self,
        structure: StructureFeedback,
        language: LanguageFeedback,
        logic: LogicFeedback
    ) -> List[str]:
        """识别改进区域"""
        areas = []
        
        areas.extend(structure.suggestions[:2])
        areas.extend(language.vocabulary_suggestions[:2])
        areas.extend(logic.suggestions[:2])
        
        return areas[:5]
    
    def _generate_revision(
        self,
        essay: str,
        structure: StructureFeedback,
        language: LanguageFeedback,
        logic: LogicFeedback
    ) -> str:
        """生成修改版本"""
        revision = f"""【修改建议】

一、结构优化
{chr(10).join(f"- {s}" for s in structure.suggestions)}

二、语言提升
{chr(10).join(f"- 改进词汇: {v['word']} → 使用更丰富表达" for v in language.vocabulary_suggestions[:3])}

三、逻辑加强
{chr(10).join(f"- {s}" for s in logic.suggestions)}

【参考修改稿】
{essay}

注: 以上为AI生成的参考修改，建议结合教师意见进行完善。"""
        
        return revision
    
    def get_writing_summary(self) -> Dict[str, Any]:
        """获取写作总结"""
        if not self.evaluation_history:
            return {"total_essays": 0, "average_score": 0}
            
        avg_score = sum(e.overall_score for e in self.evaluation_history) / len(self.evaluation_history)
        
        return {
            "total_essays": len(self.evaluation_history),
            "average_score": avg_score,
            "level_distribution": self._count_levels(),
            "average_structure_score": sum(e.structure.score for e in self.evaluation_history) / len(self.evaluation_history),
            "average_language_score": sum(e.language.score for e in self.evaluation_history) / len(self.evaluation_history),
            "average_logic_score": sum(e.logic.score for e in self.evaluation_history) / len(self.evaluation_history)
        }
    
    def _count_levels(self) -> Dict[str, int]:
        """统计等级分布"""
        counts = {}
        for eval in self.evaluation_history:
            counts[eval.level] = counts.get(eval.level, 0) + 1
        return counts
    
    def export_data(self, filepath: str):
        """导出写作数据"""
        data = {
            "agent": self.name,
            "evaluation_history": [
                {
                    "structure_score": e.structure.score,
                    "language_score": e.language.score,
                    "logic_score": e.logic.score,
                    "overall_score": e.overall_score,
                    "level": e.level,
                    "timestamp": e.timestamp
                }
                for e in self.evaluation_history
            ],
            "summary": self.get_writing_summary()
        }
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

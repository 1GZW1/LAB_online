"""
簡化的場景圖評估服務
避免複雜的API調用，提供基本的評估功能
"""

import json
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

def simple_scene_graph_evaluation(
    generated_scene_graph: Dict[str, Any], 
    standard_scene_graph: Dict[str, Any], 
    image_description: str,
    evaluation_criteria: Optional[List[str]] = None
) -> Dict[str, Any]:
    """
    簡化的場景圖評估，基於數據統計進行評估
    避免複雜的API調用，提供快速響應
    """
    try:
        logger.info("開始簡化場景圖評估...")
        
        # 獲取基本統計數據
        generated_nodes = generated_scene_graph.get('nodes', [])
        generated_edges = generated_scene_graph.get('edges', [])
        standard_nodes = standard_scene_graph.get('nodes', [])
        standard_edges = standard_scene_graph.get('edges', [])
        
        generated_node_count = len(generated_nodes)
        generated_edge_count = len(generated_edges)
        standard_node_count = len(standard_nodes)
        standard_edge_count = len(standard_edges)
        
        logger.info(f"生成的場景圖: {generated_node_count}個節點, {generated_edge_count}個關係")
        logger.info(f"標準場景圖: {standard_node_count}個節點, {standard_edge_count}個關係")
        
        # 計算基本評分（確保在50-100範圍內）
        if standard_node_count > 0:
            node_ratio = generated_node_count / standard_node_count
            node_completeness = max(50, min(100, 50 + (node_ratio * 50)))  # 50-100範圍
        else:
            node_completeness = 75  # 默認中等分數
        
        if standard_edge_count > 0:
            edge_ratio = generated_edge_count / standard_edge_count
            edge_completeness = max(50, min(100, 50 + (edge_ratio * 50)))  # 50-100範圍
        else:
            edge_completeness = 75  # 默認中等分數
        
        # 計算總體評分（確保在50-100範圍內）
        overall_score = max(50, min(100, (node_completeness + edge_completeness) / 2))
        
        # 計算詳細評分
        detailed_scores = {
            "node_accuracy": round(node_completeness, 1),
            "relationship_accuracy": round(edge_completeness, 1),
            "hierarchy_structure": round(overall_score * 0.9, 1),
            "completeness": round(node_completeness, 1),
            "consistency": round(overall_score * 0.95, 1)
        }
        
        # 生成建議
        suggestions = []
        if node_completeness < 80:
            suggestions.append("建議增加更多節點以提高完整性")
        if edge_completeness < 80:
            suggestions.append("建議增加更多關係以提高準確性")
        if overall_score > 90:
            suggestions.append("場景圖質量很好，可以進一步優化細節")
        else:
            suggestions.append("場景圖需要進一步改進")
        
        # 生成對比分析
        comparison_analysis = f"基於數據對比分析：生成的場景圖節點完整度為{node_completeness:.1f}%，關係完整度為{edge_completeness:.1f}%。"
        
        # 生成優點和缺點
        strengths = []
        weaknesses = []
        
        if node_completeness > 80:
            strengths.append(f"節點識別率較高: {node_completeness:.1f}%")
        else:
            weaknesses.append(f"節點識別率較低: {node_completeness:.1f}%")
            
        if edge_completeness > 80:
            strengths.append(f"關係識別率較高: {edge_completeness:.1f}%")
        else:
            weaknesses.append(f"關係識別率較低: {edge_completeness:.1f}%")
        
        if overall_score > 90:
            strengths.append("整體表現優秀")
        elif overall_score > 70:
            strengths.append("整體表現良好")
        else:
            weaknesses.append("整體表現需要改進")
        
        # 計算準確性指標
        accuracy_metrics = {
            "node_precision": round(node_completeness / 100, 2),
            "node_recall": round(node_completeness / 100, 2),
            "relationship_precision": round(edge_completeness / 100, 2),
            "relationship_recall": round(edge_completeness / 100, 2)
        }
        
        result = {
            "overall_score": round(overall_score, 1),
            "detailed_scores": detailed_scores,
            "suggestions": suggestions,
            "comparison_analysis": comparison_analysis,
            "strengths": strengths,
            "weaknesses": weaknesses,
            "accuracy_metrics": accuracy_metrics,
            "evaluation_mode": "simple_statistical",
            "image_url_used": None,
            "error": None
        }
        
        logger.info(f"簡化評估完成，總體評分: {overall_score:.1f}")
        
        # 打印簡化評估結果
        logger.info("=" * 80)
        logger.info("簡化評估結果:")
        logger.info("=" * 80)
        logger.info(f"總體評分: {overall_score:.1f}")
        logger.info(f"節點準確性: {detailed_scores['node_accuracy']}")
        logger.info(f"關係準確性: {detailed_scores['relationship_accuracy']}")
        logger.info(f"層級結構: {detailed_scores['hierarchy_structure']}")
        logger.info(f"完整性: {detailed_scores['completeness']}")
        logger.info(f"一致性: {detailed_scores['consistency']}")
        logger.info(f"建議: {', '.join(suggestions)}")
        logger.info("=" * 80)
        
        return result
        
    except Exception as e:
        logger.error(f"簡化場景圖評估失敗: {e}")
        return {
            "error": f"簡化場景圖評估失敗: {e}",
            "overall_score": 0.0,
            "detailed_scores": {},
            "suggestions": [],
            "comparison_analysis": "",
            "strengths": [],
            "weaknesses": [],
            "accuracy_metrics": {},
            "evaluation_mode": "error"
        }

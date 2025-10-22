#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'ai-knowledge-graph'))

from ai_knowledge_graph.src.knowledge_graph.generate_graph import generate_knowledge_graph

def test_kg_extraction():
    text = """这是一个室内场景，似乎在一家快餐店内，女孩坐在靠窗的座位上，光线明亮，窗外可以看到模糊的绿色景物，桌子旁有木质格栅。小女孩头上戴着红色发夹，红色外套里面穿了一件黄色衣服。餐盘在小女孩的左边，沙拉碗中有黄瓜片和其他蔬菜，饮料是粉色的，看起来像草莓奶昔。"""
    
    print("測試文本:")
    print(text)
    print("\n" + "="*50 + "\n")
    
    try:
        result = generate_knowledge_graph(text, stage=1)
        print("提取的三元組:")
        print(result)
    except Exception as e:
        print(f"錯誤: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_kg_extraction()

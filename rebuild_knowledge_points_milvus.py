#!/usr/bin/env python3
"""
重建物理和化学知识点的Milvus索引
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

import pandas as pd
from app.utils.db_milvus import get_milvus_client
from app.utils.llm_client import get_llm_client
from pymilvus import utility

def rebuild_knowledge_points():
    """重建知识点Milvus索引"""
    
    milvus_client = get_milvus_client()
    llm_client = get_llm_client()
    
    milvus_client.connect()
    
    collection_name = "knowledge_points"
    
    if utility.has_collection(collection_name):
        print(f"删除旧的 {collection_name} collection...")
        milvus_client.drop_collection(collection_name)
    
    print(f"创建新的 {collection_name} collection...")
    milvus_client.create_collection(collection_name, dim=2048)
    
    excel_files = [
        ("doc/1765174242042物理知识点数据.xlsx", "物理"),
        ("doc/1765330522040化学知识点数据.xlsx", "化学"),
    ]
    
    all_data = {
        "id": [],
        "chunk_id": [],
        "vector": [],
        "content": [],
        "metadata": []
    }
    
    item_id = 0
    
    for file_path, subject in excel_files:
        if not os.path.exists(file_path):
            print(f"文件不存在: {file_path}")
            continue
        
        print(f"\n处理 {subject} 知识点: {file_path}")
        
        try:
            df = pd.read_excel(file_path)
            print(f"读取到 {len(df)} 行数据")
            
            for idx, row in df.iterrows():
                item_id += 1
                
                knowledge_point = str(row.iloc[0]).strip() if len(row) > 0 else ""
                
                if not knowledge_point or knowledge_point.lower() == 'nan':
                    continue
                
                module = str(row.iloc[1]).strip() if len(row) > 1 else ""
                block = str(row.iloc[2]).strip() if len(row) > 2 else ""
                
                if module.lower() == 'nan':
                    module = ""
                if block.lower() == 'nan':
                    block = ""
                
                print(f"[{item_id}] {knowledge_point[:50]}... ({subject})")
                
                try:
                    vector = llm_client.get_embedding(knowledge_point)
                    
                    all_data["id"].append(f"kp_{subject}_{item_id}")
                    all_data["chunk_id"].append(f"kp_{subject}_{item_id}")
                    all_data["vector"].append(vector)
                    all_data["content"].append(knowledge_point[:65535])
                    all_data["metadata"].append({
                        "subject": subject,
                        "module": module,
                        "block": block
                    })
                    
                except Exception as e:
                    print(f"  向量化失败: {e}")
                    continue
        
        except Exception as e:
            print(f"处理文件失败: {e}")
            continue
    
    if all_data["id"]:
        print(f"\n插入 {len(all_data['id'])} 个知识点到Milvus...")
        try:
            milvus_client.insert(collection_name, [
                all_data["id"],
                all_data["chunk_id"],
                all_data["vector"],
                all_data["content"],
                all_data["metadata"]
            ])
            print("✓ 知识点插入成功")
        except Exception as e:
            print(f"✗ 知识点插入失败: {e}")
            raise
    else:
        print("没有有效的知识点数据")
    
    milvus_client.close()
    print("\n✓ 知识点Milvus重建完成")

if __name__ == "__main__":
    rebuild_knowledge_points()
"""
知识点导入脚本
将 CSV/Excel 中的知识点数据向量化后存入 Milvus
"""

import sys
import csv
import logging
from pathlib import Path
from typing import List, Dict
from tqdm import tqdm
import pandas as pd

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.utils.llm_client import get_llm_client
from app.utils.db_milvus import get_milvus_client
from app.config import get_settings

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class KnowledgePointImporter:
    """知识点导入器"""

    def __init__(self):
        self.llm_client = get_llm_client()
        self.milvus_client = get_milvus_client()
        self.settings = get_settings()
        self.collection_name = "knowledge_points"

    def read_file(self, file_path: str) -> List[Dict]:
        """
        读取 CSV 或 Excel 文件

        Args:
            file_path: 文件路径 (支持 .csv, .xlsx, .xls)

        Returns:
            知识点数据列表
        """
        knowledge_points = []
        file_path_obj = Path(file_path)
        file_ext = file_path_obj.suffix.lower()

        logger.info(f"开始读取文件: {file_path}")

        try:
            # 根据文件类型选择读取方式
            if file_ext == '.csv':
                with open(file_path, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)
            elif file_ext in ['.xlsx', '.xls']:
                df = pd.read_excel(file_path)
                rows = df.to_dict('records')
            else:
                raise ValueError(f"不支持的文件格式: {file_ext}，仅支持 .csv, .xlsx, .xls")

            # 处理数据行
            for row in rows:
                # 组合知识点信息
                module = str(row.get('模块主题', '')).strip()
                block = str(row.get('知识块', '')).strip()
                tag = str(row.get('知识标签', '')).strip()

                # 过滤掉 NaN 和空值
                if tag and tag != 'nan' and tag != 'None':
                    knowledge_points.append({
                        'module': module,
                        'block': block,
                        'tag': tag,
                        # 组合成完整描述，用于向量化
                        'full_text': f"{module} {block} {tag}",
                        # 知识标签作为主要显示名称
                        'display_name': tag
                    })

            logger.info(f"✓ 读取完成，共 {len(knowledge_points)} 个知识点")
            return knowledge_points

        except Exception as e:
            logger.error(f"读取文件失败: {e}")
            raise

    def vectorize_knowledge_points(self, knowledge_points: List[Dict]) -> List[Dict]:
        """
        将知识点向量化

        Args:
            knowledge_points: 知识点数据列表

        Returns:
            包含向量的知识点数据列表
        """
        logger.info("开始向量化知识点...")

        # 批量获取向量（提高效率）
        # 注意：SiliconFlow API 的最大 batch size 是 32
        batch_size = 32
        for i in tqdm(range(0, len(knowledge_points), batch_size), desc="向量化进度"):
            batch = knowledge_points[i:i+batch_size]
            texts = [kp['full_text'] for kp in batch]

            try:
                # 批量获取 embedding
                vectors = self.llm_client.get_embeddings_batch(texts)

                # 将向量添加到知识点数据中
                for kp, vector in zip(batch, vectors):
                    kp['vector'] = vector

            except Exception as e:
                logger.error(f"批量向量化失败: {e}")
                # 如果批量失败，尝试单个处理
                for kp in batch:
                    try:
                        vector = self.llm_client.get_embedding(kp['full_text'])
                        kp['vector'] = vector
                    except Exception as e2:
                        logger.error(f"单个向量化失败 [{kp['tag']}]: {e2}")
                        kp['vector'] = None

        # 过滤掉向量化失败的数据
        valid_kps = [kp for kp in knowledge_points if kp.get('vector')]
        logger.info(f"✓ 向量化完成，有效数据: {len(valid_kps)} 个")

        return valid_kps

    def import_to_milvus(self, knowledge_points: List[Dict], subject: str = None):
        """
        将知识点导入 Milvus

        Args:
            knowledge_points: 包含向量的知识点数据列表
            subject: 学科名称（用于生成唯一ID）
        """
        logger.info(f"开始导入到 Milvus collection: {self.collection_name}")

        if not knowledge_points:
            logger.warning("没有数据需要导入")
            return

        # 获取向量维度
        dim = len(knowledge_points[0]['vector'])
        logger.info(f"向量维度: {dim}")

        # 创建或获取 collection
        collection = self.milvus_client.create_collection(
            collection_name=self.collection_name,
            dim=dim
        )

        # 准备数据
        ids = []
        chunk_ids = []
        vectors = []
        contents = []
        metadatas = []

        # 生成ID前缀
        import time
        prefix = subject if subject else str(int(time.time()))

        for i, kp in enumerate(knowledge_points):
            kp_id = f"{prefix}_kp_{i}"
            ids.append(kp_id)
            chunk_ids.append(kp_id)
            vectors.append(kp['vector'])
            contents.append(kp['display_name'])  # 知识标签作为内容
            metadatas.append({
                'module': kp['module'],
                'block': kp['block'],
                'tag': kp['tag'],
                'full_text': kp['full_text'],
                'subject': subject if subject else 'unknown'
            })

        # 构建插入数据
        data = [ids, chunk_ids, vectors, contents, metadatas]

        logger.info(f"准备插入 {len(ids)} 条数据...")

        try:
            self.milvus_client.insert(self.collection_name, data)
            logger.info(f"✓✓✓ 成功导入 {len(ids)} 个知识点到 Milvus")
        except Exception as e:
            logger.error(f"导入 Milvus 失败: {e}")
            raise

    def run(self, file_path: str, force_recreate: bool = False, subject: str = None):
        """
        执行完整的导入流程

        Args:
            file_path: 文件路径 (CSV 或 Excel)
            force_recreate: 是否强制重建 collection
            subject: 学科名称
        """
        logger.info("="*60)
        logger.info("开始知识点导入流程")
        logger.info("="*60)

        # 如果需要强制重建，先删除旧的 collection
        if force_recreate:
            logger.info(f"强制重建模式：删除旧的 collection '{self.collection_name}'")
            try:
                # 确保已连接
                self.milvus_client.connect()
                self.milvus_client.drop_collection(self.collection_name)
                logger.info(f"✓ 已删除旧 collection '{self.collection_name}'")
            except Exception as e:
                logger.warning(f"删除旧 collection 失败（可能不存在）: {e}")

        # 步骤1: 读取文件
        knowledge_points = self.read_file(file_path)

        if not knowledge_points:
            logger.error("文件为空或格式不正确")
            return

        # 步骤2: 向量化
        knowledge_points = self.vectorize_knowledge_points(knowledge_points)

        # 步骤3: 导入 Milvus
        self.import_to_milvus(knowledge_points, subject=subject)

        logger.info("="*60)
        logger.info("✓✓✓ 知识点导入完成！")
        logger.info("="*60)

    def run_batch(self, file_paths: List[str], force_recreate: bool = False):
        """
        批量导入多个文件

        Args:
            file_paths: 文件路径列表
            force_recreate: 是否强制重建 collection
        """
        logger.info("="*60)
        logger.info("开始批量知识点导入流程")
        logger.info(f"共 {len(file_paths)} 个文件")
        logger.info("="*60)

        # 如果需要强制重建，先删除旧的 collection（只删除一次）
        if force_recreate:
            logger.info(f"强制重建模式：删除旧的 collection '{self.collection_name}'")
            try:
                # 确保已连接
                self.milvus_client.connect()
                self.milvus_client.drop_collection(self.collection_name)
                logger.info(f"✓ 已删除旧 collection '{self.collection_name}'")
            except Exception as e:
                logger.warning(f"删除旧 collection 失败（可能不存在）: {e}")

        # 处理每个文件
        for idx, file_path in enumerate(file_paths, 1):
            logger.info(f"\n[{idx}/{len(file_paths)}] 处理文件: {file_path}")

            # 从文件名提取学科信息
            file_name = Path(file_path).stem
            if '物理' in file_name:
                subject = 'physics'
            elif '化学' in file_name:
                subject = 'chemistry'
            elif '数学' in file_name:
                subject = 'math'
            elif '生物' in file_name:
                subject = 'biology'
            else:
                subject = file_name

            logger.info(f"学科标识: {subject}")

            # 步骤1: 读取文件
            knowledge_points = self.read_file(file_path)

            if not knowledge_points:
                logger.warning(f"文件为空或格式不正确，跳过: {file_path}")
                continue

            # 步骤2: 向量化
            knowledge_points = self.vectorize_knowledge_points(knowledge_points)

            # 步骤3: 导入 Milvus（后续文件不重建）
            self.import_to_milvus(knowledge_points, subject=subject)

        logger.info("\n" + "="*60)
        logger.info("✓✓✓ 批量知识点导入完成！")
        logger.info("="*60)


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(description='导入知识点到 Milvus')
    parser.add_argument(
        '--file',
        type=str,
        nargs='+',
        required=True,
        help='文件路径，支持多个文件 (支持 .csv, .xlsx, .xls)'
    )
    parser.add_argument(
        '--force',
        action='store_true',
        help='强制重建 collection'
    )
    parser.add_argument(
        '--subject',
        type=str,
        help='学科名称（单文件导入时使用）'
    )

    args = parser.parse_args()

    # 检查文件是否存在
    file_paths = args.file
    for file_path in file_paths:
        if not Path(file_path).exists():
            logger.error(f"文件不存在: {file_path}")
            sys.exit(1)

    # 执行导入
    importer = KnowledgePointImporter()

    if len(file_paths) == 1:
        # 单文件导入
        importer.run(file_path=file_paths[0], force_recreate=args.force, subject=args.subject)
    else:
        # 批量导入
        importer.run_batch(file_paths=file_paths, force_recreate=args.force)


if __name__ == '__main__':
    main()

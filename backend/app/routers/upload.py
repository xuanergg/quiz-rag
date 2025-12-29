"""
文件上传路由层
提供文件上传、解析、分块和标签生成功能
"""

from fastapi import APIRouter, HTTPException, status, Depends, UploadFile, File, Form, BackgroundTasks
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Dict, Optional
from datetime import datetime
from bson import ObjectId
import os
import shutil
from pathlib import Path
import logging

from app.utils.db_mongo import get_db, get_fresh_db
from app.utils.jwt_utils import verify_token
from app.utils.minio_client import get_minio_client
from app.services.document_parser import DocumentParserService
from app.services.chunker import ChunkerService
from app.services.tagger import TaggerService
from app.services.vector_store import VectorStoreService
from app.services.quiz_parser_service import QuizParserService
from app.services.mistral_ocr_service import MistralOCRService
from app.services.content_validator import get_content_validator
from jose import JWTError

# 配置日志
logger = logging.getLogger(__name__)
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# 创建认证路由
router = APIRouter(
    tags=["文件上传"]
)

# JWT认证依赖
security = HTTPBearer()

# 文件上传目录
UPLOAD_DIR = Path(__file__).parent.parent.parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    """
    JWT令牌验证依赖函数

    Args:
        credentials: HTTP Bearer令牌

    Returns:
        用户信息字典

    Raises:
        HTTPException: 如果令牌无效或过期
    """
    try:
        token = credentials.credentials
        payload = verify_token(token)
        return payload
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="无效或过期的令牌",
            headers={"WWW-Authenticate": "Bearer"},
        )


async def process_document(
    dataset_id: str,
    file_path: str,
    kb_id: str,
    file_name: str,
    subject: str = "通用",
    exam_title: Optional[str] = None
):
    """
    后台处理文档（解析、分块、打标签）

    Args:
        dataset_id: 数据集ID
        file_path: 文件路径
        kb_id: 知识库ID
        file_name: 文件名
        subject: 学科名称，默认为"通用"
        exam_title: 试卷标题（可选）
    """
    db = get_db()
    dataset_collection = db["datasets"]
    chunks_collection = db["chunks"]

    logger.info(f"=" * 80)
    logger.info(f"开始处理文档: dataset_id={dataset_id}, file={file_name}, subject={subject}")
    logger.info(f"文件路径: {file_path}")
    logger.info(f"=" * 80)

    try:
        # 更新状态为解析中
        logger.info(f"[步骤 1/5] 更新数据集状态为'解析中'...")
        dataset_collection.update_one(
            {"_id": ObjectId(dataset_id)},
            {"$set": {"parsed_status": "parsing"}}
        )
        logger.info(f"[步骤 1/5] ✓ 状态更新成功")

        # 1. 解析文档
        logger.info(f"[步骤 2/5] 开始解析文档（学科: {subject}）...")
        parser = DocumentParserService()
        parsed_result = parser.parse_document(file_path, subject)
        parsed_content = parsed_result['content']
        logger.info(f"[步骤 2/5] ✓ 文档解析完成")
        logger.info(f"  - 内容长度: {len(parsed_content)} 字符")
        logger.info(f"  - 图片数量: {len(parsed_result.get('images', []))}")
        logger.info(f"  - 行内公式: {parsed_result['metadata'].get('inline_formulas_count', 0)}")
        logger.info(f"  - 块级公式: {parsed_result['metadata'].get('block_formulas_count', 0)}")

        # 2. 分块
        logger.info(f"[步骤 3/5] 开始文档分块...")
        chunker = ChunkerService()
        chunks = chunker.chunk_document(parsed_content, subject)
        logger.info(f"[步骤 3/5] ✓ 文档分块完成")
        logger.info(f"  - 分块数量: {len(chunks)}")
        logger.info(f"  - 平均每块: {sum(c.get('tokens', 0) for c in chunks) // len(chunks) if chunks else 0} tokens")

        # 3. 打标签
        logger.info(f"[步骤 4/5] 开始为 {len(chunks)} 个分块生成标签...")
        tagger = TaggerService()
        tagged_chunks = []
        for idx, chunk in enumerate(chunks, 1):
            logger.info(f"  - 处理分块 {idx}/{len(chunks)}: {chunk.get('question_number', 'N/A')} ({chunk.get('tokens', 0)} tokens)")
            tags = tagger.generate_tags(chunk["content"], subject)
            chunk["tags"] = tags
            tagged_chunks.append(chunk)
            logger.info(f"    ✓ 标签生成完成: 知识点={len(tags.get('knowledge_points', []))}, 难度={tags.get('difficulty', 'N/A')}")
        logger.info(f"[步骤 4/5] ✓ 所有标签生成完成")

        # 4. 存储向量到Milvus
        logger.info(f"[步骤 5/5] 开始存储到数据库...")
        vector_store = VectorStoreService()

        # 保存到MongoDB和准备向量数据
        chunk_docs = []
        vector_chunks = []  # 为 Milvus 准备的数据

        for idx, chunk in enumerate(tagged_chunks):
            # 生成唯一的chunk_id，格式: kb_{kb_id}_dataset_{dataset_id}_chunk_{idx}
            # 这样MongoDB和Milvus使用同一个ID，保持一致性
            chunk_id = f"kb_{kb_id}_dataset_{dataset_id}_chunk_{idx}"

            # MongoDB文档
            chunk_doc = {
                "_id": chunk_id,
                "dataset_id": dataset_id,
                "kb_id": kb_id,
                "text": chunk["content"],
                "tags": chunk.get("tags", {}),
                "metadata": chunk.get("metadata", {}),
                "question_type": chunk.get("question_type", "未知"),
                "question_number": chunk.get("question_number", ""),
                "tokens": chunk.get("tokens", 0),
                "created_at": datetime.utcnow()
            }
            chunk_docs.append(chunk_doc)

            # Milvus向量数据（按照VectorStoreService期望的格式）
            vector_chunks.append({
                "chunk_id": chunk_id,  # 使用相同的chunk_id
                "content": chunk["content"],
                "metadata": {
                    "dataset_id": dataset_id,
                    "kb_id": kb_id,
                    "tags": chunk.get("tags", {}),
                    "question_type": chunk.get("question_type", "未知"),
                    "question_number": chunk.get("question_number", "")
                }
            })

        # 批量插入到MongoDB
        if chunk_docs:
            logger.info(f"  - 插入 {len(chunk_docs)} 个分块到 MongoDB...")
            chunks_collection.insert_many(chunk_docs)
            logger.info(f"    ✓ MongoDB 插入成功")

        # 批量插入到Milvus
        if vector_chunks:
            logger.info(f"  - 插入 {len(vector_chunks)} 个向量到 Milvus...")
            vector_store.store_vectors(kb_id, vector_chunks)
            logger.info(f"    ✓ Milvus 插入成功")

        # 更新数据集状态为完成
        logger.info(f"  - 更新数据集状态为'完成'...")
        dataset_collection.update_one(
            {"_id": ObjectId(dataset_id)},
            {
                "$set": {
                    "upload_status": "completed",
                    "parsed_status": "completed",
                    "chunk_count": len(chunk_docs)
                }
            }
        )
        logger.info(f"[步骤 5/5] ✓ 数据存储完成")

        logger.info(f"=" * 80)
        logger.info(f"✓✓✓ 文档处理成功完成: {file_name}")
        logger.info(f"  - 总分块数: {len(chunk_docs)}")
        logger.info(f"  - 总耗时: 完成")
        logger.info(f"=" * 80)

    except Exception as e:
        logger.error(f"=" * 80)
        logger.error(f"✗✗✗ 文档处理失败: {file_name}")
        logger.error(f"错误类型: {type(e).__name__}")
        logger.error(f"错误信息: {str(e)}")
        logger.error(f"=" * 80)

        # 更新状态为失败
        dataset_collection.update_one(
            {"_id": ObjectId(dataset_id)},
            {
                "$set": {
                    "upload_status": "failed",
                    "parsed_status": "failed",
                    "error_message": str(e)
                }
            }
        )

        # 打印详细的堆栈跟踪
        import traceback
        logger.error("详细错误堆栈:")
        logger.error(traceback.format_exc())


@router.post(
    "/",
    status_code=status.HTTP_202_ACCEPTED,
    summary="上传文件",
    description="上传DOCX文档或PDF文件"
)
async def upload_quiz(
    background_tasks: BackgroundTasks,
    subject: str = Form(..., description="学科名称（如：物理、数学、化学等）"),
    exam_title: Optional[str] = Form(None, description="试卷标题（可选，不提供则自动提取）"),
    file: UploadFile = File(..., description="要上传的DOCX或PDF试卷文件"),
    current_user: dict = Depends(get_current_user)
) -> Dict:
    """
    上传试卷并进行结构化处理

    Args:
        background_tasks: FastAPI后台任务
        subject: 学科名称
        exam_title: 试卷标题（可选）
        file: 上传的试卷文件
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Returns:
        包含处理结果的字典
    """
    db = get_db()
    kb_collection = db["knowledge_bases"]
    dataset_collection = db["datasets"]

    # 检查知识库是否存在
    if not ObjectId.is_valid(kb_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的知识库ID格式"
        )

    kb_doc = kb_collection.find_one({"_id": ObjectId(kb_id)})
    if not kb_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"知识库 {kb_id} 不存在"
        )

    # 验证文件类型
    if not file.filename.endswith(('.docx', '.doc', '.pdf', '.txt')):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="仅支持 .docx, .doc, .pdf, .txt 文件格式"
        )

    # 保存文件到本地磁盘
    file_path = UPLOAD_DIR / f"{datetime.utcnow().timestamp()}_{file.filename}"

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文件保存失败: {str(e)}"
        )

    # 创建数据集记录
    dataset_doc = {
        "kb_id": kb_id,
        "name": exam_title or file.filename,
        "file_name": file.filename,
        "file_path": str(file_path),
        "upload_status": "uploading",
        "parsed_status": "pending",
        "created_at": datetime.utcnow(),
        "uploaded_by": current_user.get("user_id")
    }

    result = dataset_collection.insert_one(dataset_doc)
    dataset_id = str(result.inserted_id)

    # 添加后台任务处理文档
    background_tasks.add_task(
        process_document,
        dataset_id=dataset_id,
        file_path=str(file_path),
        kb_id=kb_id,
        file_name=file.filename,
        subject=subject,
        exam_title=exam_title
    )

    return {
        "dataset_id": dataset_id,
        "message": "文件上传成功，正在后台处理",
        "status": "processing"
    }


@router.get(
    "/status/{dataset_id}",
    summary="获取上传状态",
    description="查看文档处理的当前状态"
)
async def get_upload_status(
    dataset_id: str,
    current_user: dict = Depends(get_current_user)
) -> Dict:
    """
    获取文件上传状态

    Args:
        dataset_id: 数据集ID
        current_user: 通过当前登录用户（从JWT令牌中提取）

    Returns:
        包含处理信息的字典

    Raises:
        HTTPException: 如果数据集不存在
    """
    db = get_db()
    dataset_collection = db["datasets"]

    # 验证ObjectId格式
    if not ObjectId.is_valid(dataset_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的数据集ID格式"
        )

    # 获取数据集
    dataset_doc = dataset_collection.find_one({"_id": ObjectId(dataset_id)})

    if not dataset_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"数据集 {dataset_id} 不存在"
        )

    return {
        "dataset_id": dataset_id,
        "file_name": dataset_doc["file_name"],
        "upload_status": dataset_doc.get("upload_status", "pending"),
        "parsed_status": dataset_doc.get("parsed_status", "pending"),
        "chunk_count": dataset_doc.get("chunk_count", 0),
        "error_message": dataset_doc.get("error_message"),
        "created_at": dataset_doc["created_at"].isoformat()
    }


async def process_quiz(
    quiz_id: str,
    file_path: str,
    subject: str,
    exam_title: Optional[str] = None
):
    """后台处理试卷（使用 Mistral OCR 进行结构化提取）"""
    logger.info(f"处理试卷: quiz_id={quiz_id}, subject={subject}, file={Path(file_path).name}")

    try:
        # 更新状态为处理中
        get_db()["structured_quizzes"].update_one(
            {"_id": ObjectId(quiz_id)},
            {"$set": {"status": "processing"}}
        )

        # 使用 Mistral OCR 服务解析 PDF（图片自动上传 MinIO）
        logger.info("使用 Mistral OCR 解析 PDF...")
        mistral_ocr = MistralOCRService()
        ocr_result = mistral_ocr.parse_quiz(
            pdf_path=file_path,
            subject=subject,
            exam_title=exam_title,
            quiz_id=quiz_id  # 传递 quiz_id 用于 MinIO 对象命名
        )

        # 提取结果（图片已上传 MinIO，Markdown 已使用 MinIO URL）
        original_content = ocr_result['content']
        images = ocr_result['images']  # 包含 MinIO URL
        exam_title = ocr_result['exam_title']

        # 使用 QuizParserService 进行结构化处理
        logger.info("进行结构化处理...")
        quiz_parser = QuizParserService()
        structured_content = quiz_parser.content_processor.structurize_quiz_by_questions(
            markdown_content=original_content,
            subject=subject,
            exam_title=exam_title,
            knowledge_points=[]
        )

        # 更新知识点
        structured_content = quiz_parser.question_parser.update_questions_knowledge_points(
            structured_content,
            subject
        )

        # 质量验证
        validator = get_content_validator()
        validation_results = validator.validate_all(
            original_content=original_content,
            structured_content=structured_content,
            original_images=[img.get('url', img.get('full_path', '')) for img in images],
            metadata=ocr_result['metadata']
        )

        # 更新数据库
        get_fresh_db()["structured_quizzes"].update_one(
            {"_id": ObjectId(quiz_id)},
            {
                "$set": {
                    "status": "completed",
                    "structured_content": structured_content,
                    "original_content": original_content,
                    "exam_title": exam_title,
                    "images": images,
                    "quality_score": validation_results.get('score', 100),
                    "metadata": {
                        **ocr_result['metadata'],
                        'validation': validation_results
                    },
                    "completed_at": datetime.utcnow()
                }
            }
        )

        logger.info(f"✓ 试卷处理完成: quiz_id={quiz_id}")
        logger.info(f"  - OCR 方法: Mistral")
        logger.info(f"  - 图片数: {len(images)}")
        logger.info(f"  - 质量分数: {validation_results.get('score', 100)}")

    except Exception as e:
        logger.error(f"✗ 试卷处理失败: {e}")

        try:
            get_fresh_db()["structured_quizzes"].update_one(
                {"_id": ObjectId(quiz_id)},
                {
                    "$set": {
                        "status": "failed",
                        "error_message": str(e),
                        "failed_at": datetime.utcnow()
                    }
                }
            )
        except Exception as db_err:
            logger.error(f"更新失败状态也失败: {db_err}")

        import traceback
        logger.error(traceback.format_exc())


@router.post(
    "/quiz",
    status_code=status.HTTP_202_ACCEPTED,
    summary="上传试卷进行结构化处理",
    description="上传PDF格式的试卷文件，系统会自动进行结构化提取"
)
async def upload_quiz(
    background_tasks: BackgroundTasks,
    subject: str = Form(..., description="学科名称（如：物理、数学、化学等）"),
    exam_title: Optional[str] = Form(None, description="试卷标题（可选，不提供则自动提取）"),
    file: UploadFile = File(..., description="要上传的PDF试卷文件"),
    current_user: dict = Depends(get_current_user)
) -> Dict:
    """
    上传试卷并进行结构化处理

    工作流程：
    1. 上传试卷文件（支持 PDF 格式）
    2. 使用 DocLayout-YOLO 检测文档布局（figure, formula, table, text等）
    3. 使用 Pix2Text MFD+MFR 检测并识别数学公式为 LaTeX
    4. 提取表格、图片等结构化内容
    5. 使用大模型进行结构化提取（带占位符保护）
    6. 进行质量检查
    7. 返回结构化的Markdown格式

    Args:
        background_tasks: FastAPI后台任务
        subject: 学科名称
        exam_title: 试卷标题（可选）
        file: 上传的PDF文件
        current_user: 当前登录用户（从JWT令牌中提取）

    Returns:
        包含试卷ID和状态的字典

    Raises:
        HTTPException: 如果文件格式错误
    """
    db = get_db()
    quiz_collection = db["structured_quizzes"]

    # 验证文件类型（仅支持 PDF）
    if not file.filename.endswith('.pdf'):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="仅支持 .pdf 文件格式"
        )

    # 先创建试卷记录获取 quiz_id
    quiz_doc = {
        "file_name": file.filename,
        "file_path": "",  # 稍后更新
        "subject": subject,
        "exam_title_provided": exam_title,
        "status": "processing",
        "created_at": datetime.utcnow(),
        "uploaded_by": current_user.get("user_id")
    }

    result = quiz_collection.insert_one(quiz_doc)
    quiz_id = str(result.inserted_id)

    # 使用 quiz_id 作为文件名保存
    file_path = UPLOAD_DIR / f"quiz_{quiz_id}_{file.filename}"

    try:
        with file_path.open("wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        # 保存失败，删除已创建的记录
        quiz_collection.delete_one({"_id": result.inserted_id})
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"文件保存失败: {str(e)}"
        )

    # 更新文件路径
    quiz_collection.update_one(
        {"_id": result.inserted_id},
        {"$set": {"file_path": str(file_path)}}
    )

    # 添加后台任务处理试卷
    background_tasks.add_task(
        process_quiz,
        quiz_id=quiz_id,
        file_path=str(file_path),
        subject=subject,
        exam_title=exam_title
    )

    return {
        "quiz_id": quiz_id,
        "message": "试卷上传成功，正在后台进行结构化处理",
        "status": "processing"
    }


@router.get(
    "/quiz/{quiz_id}",
    summary="获取结构化试卷结果",
    description="查看试卷结构化处理的结果"
)
async def get_quiz_result(
    quiz_id: str,
    current_user: dict = Depends(get_current_user)
) -> Dict:
    """
    获取结构化试卷结果

    Args:
        quiz_id: 试卷ID
        current_user: 当前登录用户（从JWT令牌中提取）

    Returns:
        包含结构化内容和质量评分的字典

    Raises:
        HTTPException: 如果试卷不存在
    """
    db = get_db()
    quiz_collection = db["structured_quizzes"]

    # 验证ObjectId格式
    if not ObjectId.is_valid(quiz_id):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="无效的试卷ID格式"
        )

    # 获取试卷
    quiz_doc = quiz_collection.find_one({"_id": ObjectId(quiz_id)})

    if not quiz_doc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"试卷 {quiz_id} 不存在"
        )

    # 构建响应
    response = {
        "quiz_id": quiz_id,
        "file_name": quiz_doc["file_name"],
        "subject": quiz_doc["subject"],
        "exam_title": quiz_doc.get("exam_title", quiz_doc.get("exam_title_provided")),
        "status": quiz_doc.get("status", "unknown"),
        "created_at": quiz_doc["created_at"].isoformat(),
    }

    # 如果处理完成，添加结构化内容
    if quiz_doc.get("status") == "completed":
        response.update({
            "structured_content": quiz_doc.get("structured_content", ""),
            "original_content": quiz_doc.get("original_content", ""),
            "images": quiz_doc.get("images", []),
            "quality_score": quiz_doc.get("quality_score", {}),
            "metadata": quiz_doc.get("metadata", {}),
            "completed_at": quiz_doc.get("completed_at", datetime.utcnow()).isoformat()
        })
    elif quiz_doc.get("status") == "failed":
        response["error_message"] = quiz_doc.get("error_message")

    return response


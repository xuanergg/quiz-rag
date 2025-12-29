

uv tool install hf

hf download vikp/surya_det2
hf download vikp/surya_layout2
hf download vikp/surya_order
hf download vikp/texify


Loading detection model vikp/surya_det2 on device cpu with dtype torch.float32
Loading detection model vikp/surya_layout2 on device cpu with dtype torch.float32
Loading reading order model vikp/surya_order on device cpu with dtype torch.float32
Loaded texify model to cpu with torch.float32 dtype




export HF_HOME=/Users/xuan-mac/Downloads/quiz-RAG/backend/models/marker_models/huggingface
export TRANSFORMERS_CACHE=/Users/xuan-mac/Downloads/quiz-RAG/backend/models/marker_models/transformers
export TORCH_HOME=/Users/xuan-mac/Downloads/quiz-RAG/backend/models/marker_models/torch
export XDG_CACHE_HOME=/Users/xuan-mac/Downloads/quiz-RAG/backend/models/marker_models/cache

# 强制离线
export HF_HUB_OFFLINE=1
export TRANSFORMERS_OFFLINE=1


[uploads](backend/uploads)

conda deactivate


cd /Users/xuan-mac/Downloads/quiz-RAG/backend/scripts && rm -rf output && python docx_to_markdown_complete.py cs2.docx -o output/cs2_optimized.md

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import uvicorn
import torch
import os
from wan_inference import Wan2_2AnimatePipeline, InferenceConfig

app = FastAPI(title="Wan2.2 Animate Inference Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline = None

class InferenceRequest(BaseModel):
    task_id: str
    image_path: str
    skeleton_data: List[Dict[str, Any]]
    mode: str = "animation"
    duration: int = 10
    quality: str = "720p"
    motion_intensity: int = 50

class InferenceResponse(BaseModel):
    status: str
    video_path: Optional[str] = None
    thumbnail_path: Optional[str] = None
    duration: float
    width: int
    height: int
    message: Optional[str] = None

@app.on_event("startup")
async def startup_event():
    global pipeline
    print("Initializing Wan2.2 Animate pipeline...")
    config = InferenceConfig(
        output_dir=os.environ.get("OUTPUT_DIR", "/data/outputs"),
        temp_dir=os.environ.get("TEMP_DIR", "/data/temp"),
        device="cuda" if torch.cuda.is_available() else "cpu"
    )
    pipeline = Wan2_2AnimatePipeline(config)
    try:
        pipeline.load_models()
        print("Pipeline initialized successfully")
    except Exception as e:
        print(f"Warning: Could not load models: {e}")
        print("Running in demo mode")

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "device": "cuda" if torch.cuda.is_available() else "cpu",
        "gpu_available": torch.cuda.is_available()
    }

@app.post("/infer", response_model=InferenceResponse)
async def inference(request: InferenceRequest):
    global pipeline

    if pipeline is None:
        raise HTTPException(status_code=500, detail="Pipeline not initialized")

    try:
        print(f"Starting inference for task: {request.task_id}")

        # 检查输入文件
        if not os.path.exists(request.image_path):
            raise HTTPException(status_code=400, detail="Image file not found")

        # 生成输出路径
        output_dir = pipeline.config.output_dir
        os.makedirs(output_dir, exist_ok=True)

        output_filename = f"{request.task_id}.mp4"
        output_path = os.path.join(output_dir, output_filename)
        thumbnail_path = os.path.join(output_dir, f"{request.task_id}_thumb.jpg")

        # 计算帧数 (默认30fps)
        num_frames = request.duration * 30

        # 生成视频
        from PIL import Image
        source_image = Image.open(request.image_path)

        frames = pipeline.generate(
            source_image=source_image,
            skeleton_data=request.skeleton_data,
            mode=request.mode,
            num_frames=num_frames,
            quality=request.quality
        )

        # 保存视频
        pipeline.save_video(frames, output_path, fps=30)

        # 生成缩略图
        if frames:
            import cv2
            cv2.imwrite(thumbnail_path, frames[len(frames)//2])

        # 清理
        pipeline.cleanup()

        # 获取视频信息
        cap = cv2.VideoCapture(output_path)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        duration = cap.get(cv2.CAP_PROP_FRAME_COUNT) / 30.0
        cap.release()

        return InferenceResponse(
            status="success",
            video_path=output_path,
            thumbnail_path=thumbnail_path,
            duration=duration,
            width=width,
            height=height
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"Inference error: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/extract_skeleton")
async def extract_skeleton(video_path: str):
    """从视频中提取骨骼序列"""
    global pipeline

    if pipeline is None:
        raise HTTPException(status_code=500, detail="Pipeline not initialized")

    if not os.path.exists(video_path):
        raise HTTPException(status_code=400, detail="Video file not found")

    try:
        skeleton_data = pipeline.extract_skeleton_from_video(video_path)
        return {
            "status": "success",
            "skeleton_data": skeleton_data,
            "frame_count": len(skeleton_data)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/models/info")
async def models_info():
    """获取模型信息"""
    return {
        "model": "Wan2.2 Animate",
        "version": "2.2",
        "capabilities": {
            "animation_mode": True,
            "replace_mode": True,
            "relighting": True,
            "face_features": True
        },
        "supported_qualities": ["480p", "720p"],
        "max_duration": 30,
        "device": "cuda" if torch.cuda.is_available() else "cpu"
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

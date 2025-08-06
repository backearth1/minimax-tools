from fastapi import APIRouter, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
import requests
import json
import base64
import time
import os
from utils.rate_limiter import check_rate_limit
from utils.cleanup import create_user_session_dir

router = APIRouter()
templates = Jinja2Templates(directory="templates")

def audio_save_from_hex(audio_hex: str, session_dir: str) -> str:
    """从hex编码保存音频文件"""
    # 转换hex为bytes
    audio_bytes = bytes.fromhex(audio_hex)
    
    # 保存文件
    timestamp = int(time.time())
    file_name = f'voice_design_{timestamp}.mp3'
    file_path = os.path.join(session_dir, file_name)
    
    with open(file_path, 'wb') as file:
        file.write(audio_bytes)
    
    return file_path

@router.get("/", response_class=HTMLResponse)
async def voice_design_page(request: Request):
    return templates.TemplateResponse("voice_design.html", {"request": request})

@router.post("/design")
async def design_voice(
    request: Request,
    api_key: str = Form(...),
    prompt: str = Form(...),
    preview_text: str = Form(...)
):
    # 限流检查
    check_rate_limit(request, max_requests=5, window_seconds=300)  # 5分钟5次
    
    # 创建用户会话目录
    session_dir, session_id = create_user_session_dir()
    
    try:
        url = "https://api.minimaxi.com/v1/voice_design"
        
        payload = {
            "prompt": prompt,
            "preview_text": preview_text
        }
        
        headers = {
            'Content-Type': 'application/json',
            'Authorization': f'Bearer {api_key}',
        }
        
        response = requests.post(url, headers=headers, json=payload)
        
        # 获取 trace_id
        trace_id = response.headers.get('Trace-ID', '')
        
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="API调用失败")
        
        result = response.json()
        
        # 检查返回格式并处理trial_audio
        if 'trial_audio' not in result:
            raise HTTPException(status_code=400, detail="API返回数据格式错误：缺少trial_audio")
        
        # 处理音频数据
        trial_audio_hex = result['trial_audio']
        file_path = audio_save_from_hex(trial_audio_hex, session_dir)
        
        return {
            "status": "success",
            "message": "语音设计完成",
            "voice_id": result.get('voice_id', ''),
            "file_url": f"/voice-design/download/{session_id}/{os.path.basename(file_path)}",
            "stream_url": f"/voice-design/stream/{session_id}/{os.path.basename(file_path)}",
            "base_resp": result.get('base_resp', {}),
            "trace_id": trace_id
        }
        
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"网络请求错误: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理错误: {str(e)}")

@router.get("/download/{session_id}/{filename}")
async def download_voice(session_id: str, filename: str):
    """下载语音文件"""
    file_path = f"../tmp/{session_id}/{filename}"
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="audio/mpeg", filename=filename)
    else:
        raise HTTPException(status_code=404, detail="文件不存在或已过期")

@router.get("/stream/{session_id}/{filename}")
async def stream_voice(session_id: str, filename: str):
    """流式播放语音文件"""
    file_path = f"../tmp/{session_id}/{filename}"
    if os.path.exists(file_path):
        return FileResponse(
            file_path, 
            media_type="audio/mpeg",
            headers={
                "Accept-Ranges": "bytes",
                "Content-Disposition": "inline"
            }
        )
    else:
        raise HTTPException(status_code=404, detail="文件不存在或已过期")
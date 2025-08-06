from fastapi import APIRouter, HTTPException, Request, Form
from fastapi.responses import HTMLResponse, FileResponse
from fastapi.templating import Jinja2Templates
import requests
import json
import subprocess
import time
import os
from utils.rate_limiter import check_rate_limit
from utils.cleanup import create_user_session_dir

router = APIRouter()
templates = Jinja2Templates(directory="templates")

def audio_play_and_save(data: str, session_dir: str) -> str:
    """处理音频数据并保存"""
    # 转换hex为bytes
    audio_bytes = bytes.fromhex(data)
    
    # 保存文件
    timestamp = int(time.time())
    file_name = f'music_{timestamp}.mp3'
    file_path = os.path.join(session_dir, file_name)
    
    with open(file_path, 'wb') as file:
        file.write(audio_bytes)
    
    return file_path

@router.get("/", response_class=HTMLResponse)
async def music_page(request: Request):
    return templates.TemplateResponse("music.html", {"request": request})

@router.post("/generate")
async def generate_music(
    request: Request,
    api_key: str = Form(...),
    prompt: str = Form(...),
    lyrics: str = Form(...)
):
    # 限流检查
    check_rate_limit(request, max_requests=5, window_seconds=300)  # 5分钟5次
    
    # 创建用户会话目录
    session_dir, session_id = create_user_session_dir()
    
    try:
        url = "https://api.minimaxi.com/v1/music_generation"
        
        payload = json.dumps({
            "model": "music-1.5",
            "prompt": prompt,
            "lyrics": lyrics,
            "audio_setting": {
                "sample_rate": 44100,
                "bitrate": 256000,
                "format": "mp3"
            }
        })
        
        headers = {
            'Authorization': 'Bearer ' + api_key,
            'Content-Type': 'application/json'
        }
        
        response = requests.post(url, headers=headers, data=payload)
        
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="API调用失败")
        
        result = response.json()
        
        if 'data' not in result or 'audio' not in result['data']:
            raise HTTPException(status_code=400, detail="API返回数据格式错误")
        
        # 处理音频数据
        audio_hex = result['data']['audio']
        file_path = audio_play_and_save(audio_hex, session_dir)
        
        return {
            "status": "success",
            "message": "音乐生成成功",
            "file_url": f"/music/download/{session_id}/{os.path.basename(file_path)}",
            "stream_url": f"/music/stream/{session_id}/{os.path.basename(file_path)}",
            "trace_id": result.get('trace_id', ''),
            "base_resp": result.get('base_resp', {})
        }
        
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"网络请求错误: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理错误: {str(e)}")

@router.get("/download/{session_id}/{filename}")
async def download_music(session_id: str, filename: str):
    file_path = f"../tmp/{session_id}/{filename}"
    if os.path.exists(file_path):
        return FileResponse(file_path, media_type="audio/mpeg", filename=filename)
    else:
        raise HTTPException(status_code=404, detail="文件不存在或已过期")

@router.get("/stream/{session_id}/{filename}")
async def stream_music(session_id: str, filename: str):
    """流式播放音频文件"""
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
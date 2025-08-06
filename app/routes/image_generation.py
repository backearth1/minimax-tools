from fastapi import APIRouter, HTTPException, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import requests
import json
from utils.rate_limiter import check_rate_limit

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def image_generation_page(request: Request):
    return templates.TemplateResponse("image_generation.html", {"request": request})

@router.post("/generate")
async def generate_image(
    request: Request,
    api_key: str = Form(...),
    prompt: str = Form(...),
    aspect_ratio: str = Form("1:1"),
    n: int = Form(3),
    prompt_optimizer: bool = Form(True)
):
    # 限流检查
    check_rate_limit(request, max_requests=5, window_seconds=300)  # 5分钟5次
    
    try:
        url = "https://api.minimaxi.com/v1/image_generation"
        
        payload = json.dumps({
            "model": "image-01",
            "prompt": prompt,
            "aspect_ratio": aspect_ratio,
            "response_format": "url",
            "n": n,
            "prompt_optimizer": prompt_optimizer
        })
        
        headers = {
            'Authorization': f'Bearer {api_key}',
            'Content-Type': 'application/json'
        }
        
        response = requests.post(url, headers=headers, data=payload)
        
        # 获取 trace_id
        trace_id = response.headers.get('Trace-ID', '')
        
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="API调用失败")
        
        result = response.json()
        
        # 检查返回格式
        if 'data' not in result or 'image_urls' not in result['data']:
            raise HTTPException(status_code=400, detail="API返回数据格式错误：缺少image_urls")
        
        return {
            "status": "success",
            "message": "图片生成成功",
            "id": result.get('id', ''),
            "image_urls": result['data']['image_urls'],
            "metadata": result.get('metadata', {}),
            "base_resp": result.get('base_resp', {}),
            "trace_id": trace_id
        }
        
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"网络请求错误: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理错误: {str(e)}")

from fastapi import APIRouter, HTTPException, Request, Form, File, UploadFile
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
import base64
import requests
import os
from utils.rate_limiter import check_rate_limit
from utils.cleanup import create_user_session_dir

router = APIRouter()
templates = Jinja2Templates(directory="templates")

@router.get("/", response_class=HTMLResponse)
async def vlm_page(request: Request):
    return templates.TemplateResponse("vlm.html", {"request": request})

@router.post("/analyze")
async def analyze_image(
    request: Request,
    api_key: str = Form(...),
    question: str = Form(...),
    image_url: str = Form(None),
    image_file: UploadFile = File(None)
):
    # 限流检查
    check_rate_limit(request, max_requests=10, window_seconds=300)  # 5分钟10次
    
    try:
        # 处理图像输入
        image_content = None
        
        if image_file:
            # 上传文件处理
            session_dir, session_id = create_user_session_dir()
            file_path = os.path.join(session_dir, image_file.filename)
            
            content = await image_file.read()
            with open(file_path, "wb") as f:
                f.write(content)
            
            # 转换为base64
            image_data = base64.b64encode(content).decode('utf-8')
            image_content = {
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/{image_file.content_type.split('/')[-1]};base64,{image_data}"
                }
            }
        elif image_url:
            # URL形式
            image_content = {
                "type": "image_url",
                "image_url": {
                    "url": image_url
                }
            }
        else:
            raise HTTPException(status_code=400, detail="请提供图片URL或上传图片文件")
        
        # 构建请求
        url = "https://api.minimaxi.com/v1/chat/completions"
        
        headers = {
            'Authorization': 'Bearer ' + api_key,
            'Content-Type': 'application/json'
        }
        
        messages = [
            {
                "role": "system",
                "content": "MM智能助理是一款由MiniMax自研的，没有调用其他产品的接口的大型语言模型。MiniMax是一家中国科技公司，一直致力于进行大模型相关的研究。"
            },
            {
                "role": "user",
                "name": "用户",
                "content": [
                    {
                        "type": "text",
                        "text": question
                    },
                    image_content
                ]
            }
        ]
        
        payload = {
            "model": "MiniMax-Text-01",
            "messages": messages,
            "max_tokens": 4096
        }
        
        response = requests.post(url, headers=headers, json=payload)
        
        # 获取 trace_id
        trace_id = response.headers.get('Trace-ID', '')
        print("Trace-ID:", trace_id)
        
        if response.status_code != 200:
            raise HTTPException(status_code=response.status_code, detail="API调用失败")
        
        result = response.json()
        
        if 'choices' not in result or not result['choices']:
            raise HTTPException(status_code=400, detail="API返回数据格式错误")
        
        return {
            "status": "success",
            "message": "图像分析完成",
            "response": result['choices'][0]['message']['content'],
            "usage": result.get('usage', {}),
            "trace_id": trace_id
        }
        
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"网络请求错误: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"处理错误: {str(e)}")
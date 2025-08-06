import os
import shutil
import time
import threading
from datetime import datetime, timedelta
import asyncio

def cleanup_user_data(max_age_hours: int = 1):
    """清理用户临时数据
    
    Args:
        max_age_hours: 文件最大保存时间(小时)
    """
    temp_dir = "../tmp"
    if not os.path.exists(temp_dir):
        return
    
    cutoff_time = time.time() - (max_age_hours * 3600)
    cleaned_count = 0
    
    try:
        for item in os.listdir(temp_dir):
            item_path = os.path.join(temp_dir, item)
            
            # 检查文件/目录的修改时间
            if os.path.getmtime(item_path) < cutoff_time:
                if os.path.isdir(item_path):
                    shutil.rmtree(item_path)
                else:
                    os.remove(item_path)
                cleaned_count += 1
                
        print(f"[{datetime.now()}] 清理完成: 删除了 {cleaned_count} 个过期文件/目录")
        
    except Exception as e:
        print(f"[{datetime.now()}] 清理任务出错: {e}")

def periodic_cleanup():
    """定期清理任务"""
    while True:
        try:
            cleanup_user_data()
            # 清理限流记录
            from .rate_limiter import cleanup_expired_records
            cleanup_expired_records()
            
            # 每15分钟清理一次
            time.sleep(900)
        except Exception as e:
            print(f"定期清理任务出错: {e}")
            time.sleep(900)

def start_cleanup_task():
    """启动清理任务"""
    cleanup_thread = threading.Thread(target=periodic_cleanup, daemon=True)
    cleanup_thread.start()
    print("清理任务已启动")

def create_user_session_dir():
    """为用户会话创建临时目录"""
    import uuid
    session_id = str(uuid.uuid4())
    session_dir = f"../tmp/{session_id}"
    os.makedirs(session_dir, exist_ok=True)
    return session_dir, session_id
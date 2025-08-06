import time
from collections import defaultdict
from fastapi import HTTPException, Request
import threading

# 内存中的限流计数器
rate_limit_store = defaultdict(list)
lock = threading.Lock()

def check_rate_limit(request: Request, max_requests: int = 10, window_seconds: int = 60):
    """检查限流
    
    Args:
        request: FastAPI请求对象
        max_requests: 时间窗口内最大请求数
        window_seconds: 时间窗口(秒)
    """
    client_ip = request.client.host
    current_time = time.time()
    
    with lock:
        # 清理过期记录
        rate_limit_store[client_ip] = [
            timestamp for timestamp in rate_limit_store[client_ip]
            if current_time - timestamp < window_seconds
        ]
        
        # 检查是否超过限制
        if len(rate_limit_store[client_ip]) >= max_requests:
            raise HTTPException(
                status_code=429,
                detail=f"Rate limit exceeded. Max {max_requests} requests per {window_seconds} seconds."
            )
        
        # 记录当前请求
        rate_limit_store[client_ip].append(current_time)

def cleanup_expired_records():
    """清理过期的限流记录"""
    current_time = time.time()
    with lock:
        expired_keys = []
        for ip, timestamps in rate_limit_store.items():
            # 保留1小时内的记录
            recent_timestamps = [t for t in timestamps if current_time - t < 3600]
            if recent_timestamps:
                rate_limit_store[ip] = recent_timestamps
            else:
                expired_keys.append(ip)
        
        # 删除完全过期的IP记录
        for ip in expired_keys:
            del rate_limit_store[ip]
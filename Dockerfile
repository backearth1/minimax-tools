FROM python:3.11-slim

# 设置工作目录
WORKDIR /app

# 更换为国内APT源
RUN sed -i 's/deb.debian.org/mirrors.ustc.edu.cn/g' /etc/apt/sources.list.d/debian.sources && \
    sed -i 's/security.debian.org/mirrors.ustc.edu.cn/g' /etc/apt/sources.list.d/debian.sources

# 安装系统依赖
RUN apt-get update && apt-get install -y \
    mpv \
    curl \
    && rm -rf /var/lib/apt/lists/*

# 复制需求文件
COPY requirements.txt .

# 安装Python依赖
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

# 复制应用代码
COPY app/ ./

# 创建临时目录
RUN mkdir -p /app/tmp

# 暴露端口
EXPOSE 5213

# 启动命令
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "5213"]
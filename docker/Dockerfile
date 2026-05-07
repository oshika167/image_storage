FROM python:3.9-slim

WORKDIR /app


# 1️⃣ 系统依赖（兼容 Debian 12+）

RUN apt-get update && apt-get install -y \
    gcc \
    libffi-dev \
    build-essential \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*



# 2️⃣ 升级 pip 工具链

RUN pip install --upgrade pip setuptools wheel



# 3️⃣ pip 国内源（可选）

RUN pip config set global.index-url https://pypi.tuna.tsinghua.edu.cn/simple



# 4️⃣ 安装 Python 依赖

COPY requirements.txt .

RUN pip install --no-cache-dir --default-timeout=120 -r requirements.txt


# 5️⃣ 拷贝项目代码

COPY . .



# 6️⃣ Python 路径
ENV PYTHONPATH=/app


# 7️⃣ 启动服务
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
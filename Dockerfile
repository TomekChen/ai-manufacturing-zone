FROM python:3.12-slim

WORKDIR /app

# Python 依赖（清华源，容器内构建更快）
COPY requirements.txt .
RUN pip install --no-cache-dir -i https://pypi.tuna.tsinghua.edu.cn/simple -r requirements.txt

# 后端源码：app.py + kb.py 兼容层 + rag/ 包（含离线评测题集）+ agents/ 智能体包 + notify.py 邮件 + prd_sessions.py 会话账本 + order_mail.py 订单邮件捕获
COPY app.py core.py portal.py qa.py agents_api.py webapp.py notify.py prd_sessions.py kb_admin.py kb_weknora.py mcp_endpoint.py order_mail.py approval.py web_capture.py listing.py showcase.py case_detail.py ./
COPY rag/ ./rag/
COPY agents/ ./agents/

# 前端构建产物（本地 vite build 生成 dist/ 后再构建镜像）
COPY dist/ ./dist/

# 运行时数据目录（由 compose 挂载 ./data 覆盖）
RUN mkdir -p /app/data/uploads

EXPOSE 8804

CMD ["python", "app.py"]

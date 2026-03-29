# Radio.AI Vercel 部署指南

## 部署步骤

### 1. 准备 GitHub 仓库
```bash
# 在 GitHub 创建新仓库 radio-ai
# 将以下文件推送到仓库:
- vercel_app.py
- requirements.txt  
- vercel.json
- templates/radio.html
```

### 2. 部署到 Vercel

1. 访问 https://vercel.com
2. 使用 GitHub 登录
3. 点击 "New Project"
4. 选择刚创建的 radio-ai 仓库
5. 配置设置:
   - Framework Preset: Other
   - Build Command: (留空)
   - Output Directory: (留空)
6. 点击 "Deploy"

### 3. 访问应用

部署完成后，Vercel 会提供一个 URL，例如:
`https://radio-ai.vercel.app`

## 文件说明

- `vercel_app.py` - Vercel 入口文件
- `requirements.txt` - Python 依赖
- `vercel.json` - Vercel 配置文件
- `templates/radio.html` - 前端页面

## 注意事项

1. Vercel 免费版有 100GB 带宽限制
2. Whisper 语音识别需要较大内存，可能超时
3. 建议仅使用 TTS 语音生成功能（更稳定）

## 本地测试

```bash
pip install -r requirements.txt
python vercel_app.py
# 访问 http://localhost:5000
```

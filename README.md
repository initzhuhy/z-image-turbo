---
license: apache-2.0

datasets: #关联数据集
#- 

models: #关联模型
#- 

---

# 🎨 Z-Image-Turbo

基于 **Z-Image-Turbo API** (Tongyi-MAI/Z-Image-Turbo) 的高性能文生图 Web 应用，使用 **Gradio** 框架构建。

## ✨ 特性

- 🖼️ **文生图（Text-to-Image）**：输入提示词，AI 生成高质量图片
- 🎨 **多种风格**：支持动漫、吉卜力、迪士尼、写实等多种艺术风格
- 🌐 **Web 界面**：基于 Gradio 的友好用户界面
- 📦 **批量生成**：支持一次生成多张图片（1-4张）
- 🚀 **高性能**：基于 Z-Image-Turbo 的快速图片生成
- 💾 **自动保存**：生成的图片自动保存到本地

## 🤖 技术栈

- **前端**：Gradio >= 5.44.1
- **API**：Z-Image-Turbo (https://z-api.aioec.tech)
- **模型**：Tongyi-MAI/Z-Image-Turbo
- **图片处理**：Pillow >= 11.3.0
- **Python 版本**：3.10+（推荐 3.11+）
- **其他依赖**：
  - requests >= 2.32.4
  - cloudscraper >= 1.2.71
  - python-dotenv >= 1.1.0

## 📁 项目结构

```
z-image-turbo/
├── app.py                    # 主程序（Gradio Web 界面）
├── app_streamlit.py          # Streamlit 版本界面
├── requirements.txt          # Python 依赖
├── .env                      # 环境变量配置
├── .env.example              # 环境变量示例
├── .gitignore                # Git 忽略文件
├── README.md                 # 项目文档
├── Dockerfile                # Docker 镜像配置
├── docker-compose.yml        # Docker Compose 配置
└── generated_images/         # 生成的图片目录
```

## 🚀 快速开始

### 1. 环境要求

- Python 3.10+ （推荐使用 Python 3.11+）
- pip

### 2. 安装依赖

```bash
cd z-image-turbo
pip install -r requirements.txt
```

### 3. 配置 API Key

编辑 `.env` 文件，设置您的 Z-Image-Turbo API Key：

```bash
# Z-Image-Turbo API 配置
ZIMAGE_API_URL=https://z-api.aioec.tech
ZIMAGE_API_TOKEN=your-api-key-here
```

### 4. 启动服务

```bash
python3 app.py
```

### 5. 访问应用

打开浏览器访问：

- **Gradio Web 界面**：http://localhost:7860

## 📖 使用指南

### 文生图（Text-to-Image）

1. 进入 **"✨ 文生图"** 标签页
2. 输入提示词，例如：`一只可爱的猫在花园里玩耍`
3. （可选）设置负向提示词、生成数量、风格等参数
4. 点击 **"✨ 生成图片"** 按钮
5. 等待生成完成，查看结果

**参数说明：**

- **提示词**：描述想要生成的图片内容（建议使用英文获得更好效果）
- **负向提示词**：描述不想要的内容（如：模糊、低质量）
- **生成数量**：1-4 张
- **风格**：
  - `no-style` - 原图风格
  - `3d-cute` - 3D 可爱风格
  - `ghibli` - 吉卜力风格
  - `anime` - 动漫风格
  - `pixel-art` - 像素风格
  - `disney` - 迪士尼风格
  - `pixar` - 皮克斯风格
  - `realistic` - 写实风格
  - `chibi-emoji` - 表情包风格
  - `instax` - 拍立得风格

### 图生图（开发中）

Z-Image-Turbo API 目前仅支持文生图功能，图生图功能正在开发中。

## 💡 提示词技巧

### 文生图示例

```
# 基础示例
A cute orange cat sleeping in the sunshine

# 动漫风格
Anime style girl with cherry blossom background, soft lighting

# 科幻风格
Futuristic city with neon lights, cyberpunk style, 8K ultra HD

# 油画风格
Oil painting of sunset over the ocean, warm colors, impressionist style

# 中文示例（会自动处理）
一只可爱的橘猫在阳光下睡觉
未来科技城市，霓虹灯，赛博朋克风格
```

### 负向提示词示例

```
blurry, low quality, distorted, ugly, bad anatomy
模糊、低质量、变形、丑陋
```

## 📸 生成的图片

所有生成的图片会自动保存到 `generated_images/` 目录，文件命名格式：

```
generated_20240101_123456_1234.png
```

## 🐳 Docker 部署

### 使用 Docker Compose（推荐）

```bash
# 构建并启动服务
docker-compose up -d

# 查看日志
docker-compose logs -f

# 停止服务
docker-compose down
```

### 使用 Docker

```bash
# 构建镜像
docker build -t z-image-turbo:1.0.0 .

# 运行容器
docker run -d \
  --name z-image-turbo \
  -p 7860:7860 \
  -e ZIMAGE_API_TOKEN=your-api-key \
  -v $(pwd)/generated_images:/app/generated_images \
  z-image-turbo:1.0.0

# 查看日志
docker logs -f z-image-turbo

# 停止容器
docker stop z-image-turbo
```

**Docker 镜像信息：**

- 基础镜像：`python:3.11-slim`
- 版本：`1.0.0`
- 暴露端口：7860 (Gradio)

## 🔧 API 说明

### Z-Image-Turbo API

- **Base URL**: `https://z-api.aioec.tech`
- **生成接口**: `POST /proxy/generate`
- **认证方式**: `Authorization: Bearer your-api-key`

**请求示例：**

```bash
curl -X POST "https://z-api.aioec.tech/proxy/generate" \
  -H "Authorization: Bearer your-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A beautiful sunset over mountains",
    "seed": 42
  }'
```

**响应格式：**

```json
{
  "status": "success",
  "base64": "图片的base64编码",
  "prompt": "原始提示词"
}
```

## ❓ 常见问题

### 1. 图片生成失败？

- 检查 API Key 是否正确配置
- 确认网络连接正常
- 查看控制台日志获取详细错误信息

### 2. 生成速度慢？

- 图片生成需要时间，请耐心等待
- 网络延迟可能影响响应速度

### 3. 如何获取更好的生成效果？

- 使用英文提示词通常效果更好
- 添加详细的描述和风格说明
- 使用负向提示词排除不想要的元素

## 📄 许可证

MIT License

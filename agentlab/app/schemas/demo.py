import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI


# 第一步：定位项目根目录
project_root = Path(__file__).resolve().parents[2]

# 第二步：找到 .env 文件
env_path = project_root / ".env"

# 第三步：加载环境变量
load_dotenv(dotenv_path=env_path)

# 第四步：读取 API Key
api_key = os.getenv("OPENAI_API_KEY")

# 第五步：检查 API Key 是否读取成功
print("是否找到 .env 文件：", env_path.exists())
print("是否成功读取 API Key：", bool(api_key))

# 第六步：如果没有 API Key，停止程序
if not api_key:
    raise ValueError("没有读取到 OPENAI_API_KEY，请检查 .env 文件")

# 第七步：创建 OpenAI 客户端
client = OpenAI(api_key=api_key)

# 第八步：获取模型列表
models = client.models.list()

# 第九步：打印模型 ID
for model in sorted(models.data, key=lambda m: m.id):
    print(model.id)
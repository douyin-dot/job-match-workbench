# 数智求职匹配工作台

一个面向数字经济、经管类学生的 Windows 桌面应用。应用把岗位 JD、简历版本、AI 匹配分析和投递跟进放在同一条本地业务流程中，数据保存在本机 SQLite 数据库。

## 主要功能

1. **总览面板**：查看岗位、简历、报告和进行中投递数量，以及最近跟进事项。
2. **岗位管理**：新增、编辑、删除岗位，记录公司、地点、薪资、状态和完整 JD。
3. **简历管理**：按求职方向保存多个简历版本。
4. **AI 匹配**：基于岗位 JD 与简历生成评分、优势、缺口、简历修改建议、面试问题和 7 天行动清单，报告可回看、删除。
5. **投递记录**：记录投递日期、渠道、状态、下一步动作、跟进日期和备注。
6. **设置页**：配置兼容 OpenAI Chat Completions 协议的模型服务，支持连接测试。
7. **本地持久化**：使用 SQLite，关闭应用后数据不丢失；首次启动自带示例岗位、简历和投递记录。

## 运行环境

- Windows 10/11
- Python 3.10 或更高版本
- 无需安装业务第三方依赖；界面使用 Tkinter，数据库使用 SQLite，网络请求使用标准库 `urllib`

## 启动方式

双击 `run.bat`，或在项目根目录执行：

```powershell
python -m app
```

首次启动会在以下位置创建数据库和配置文件：

```text
%APPDATA%\JobMatchWorkbench\
```

## AI 服务配置

进入“设置”页填写：

- Base URL：例如硅基流动 `https://api.siliconflow.cn/v1`，也可使用 DeepSeek `https://api.deepseek.com/v1`
- API Key：你的模型服务密钥；本地 Ollama 可留空
- 模型名称：例如 `THUDM/GLM-4-9B-0414` 或 `deepseek-chat`；免费模型、限速和价格以模型平台实时页面为准
- 超时时间：默认 45 秒；使用响应较慢的推理模型时可适当调大

也可以使用本地 Ollama 的 OpenAI 兼容地址：

```text
http://localhost:11434/v1
```

模型名称填写本机已经拉取的模型，例如 `qwen2.5:7b`。

网络失败、Key 错误、超时或模型返回格式异常时，应用会弹出错误提示，并保留当前选择和已输入内容，不会闪退。

## 打包为 EXE

安装打包工具：

```powershell
python -m pip install pyinstaller
```

执行打包脚本：

```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\build_exe.ps1
```

生成的程序位于：

```text
dist\数智求职匹配工作台\数智求职匹配工作台.exe
```

可将整个 `dist\数智求职匹配工作台` 文件夹压缩后提交或复制到其他 Windows 电脑运行。

## 目录结构

```text
app/
  main.py              # 程序入口和侧边导航
  config.py            # 本机配置
  database.py          # SQLite 表结构和示例数据
  ai.py                # 模型请求、JSON 解析和报告格式化
  ui/                  # 各功能页面
scripts/
  build_exe.ps1        # Windows 打包脚本
docs/
  选题与设计一页纸.md
  AI使用说明.md
  迭代记录.md
  演示视频脚本.md
  作品说明文档.docx
```

## 提交前仍需本人完成

1. 在“简历管理”中把示例简历替换为本人真实经历。
2. 已使用本人模型 API 完成一次真实匹配报告生成；其他使用者运行时需在设置页填写自己的 Key。
3. 按真实开发过程继续补充 Git 提交记录，不伪造提交时间和开发轮次。
4. 录制 3 分钟以内、本人出声讲解的演示视频，并展示一次 AI 接口失败或空状态处理。
5. 将代码推送到本人的 GitHub 仓库，替换作品文档中的视频链接占位符。

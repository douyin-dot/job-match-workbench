# GitHub 提交说明

当前环境未检测到 Git 命令，且 GitHub 远程仓库需要使用你本人的账号授权，因此不能直接替你创建远程仓库或推送。请在安装 Git 后按以下步骤操作。

## 一、安装并初始化

1. 安装 Git for Windows：https://git-scm.com/download/win
2. 打开 PowerShell，进入项目目录：

```powershell
cd "C:\Users\丁岳\Doubao\chats\2026-12-19\new-chat\job-match-workbench"
git init
git add .
git commit -m "初始版本：数智求职匹配工作台"
```

## 二、创建 GitHub 仓库并推送

1. 在 GitHub 网页端新建空仓库，例如 `job-match-workbench`。
2. 按网页提示执行：

```powershell
git branch -M main
git remote add origin https://github.com/你的用户名/job-match-workbench.git
git push -u origin main
```

## 三、关于三轮迭代记录

不建议把一次性生成的代码人为拆成三个旧提交，也不建议修改系统时间伪造开发历史。更稳妥的做法是在当前初始版本之后，结合真实使用和本人修改继续形成至少三轮提交，例如：

1. 第一轮：配置真实模型 Key，根据返回结果调整提示词，并记录修改前后的报告差异。
2. 第二轮：补充一个你自己需要的小功能或校验规则，例如岗位关键词筛选、报告导出、投递状态统计。
3. 第三轮：根据打包测试或同学试用反馈修复问题，完善 README、截图和演示视频。

每次修改后执行：

```powershell
git add .
git commit -m "说明本次真实修改内容"
git push
```

如果课程要求提交时已经存在三轮记录，应在作品文档中如实说明哪些代码由 AI 辅助生成、本人随后做了哪些修改和验证；不要把未发生的用户反馈、提交时间或测试结果写成事实。

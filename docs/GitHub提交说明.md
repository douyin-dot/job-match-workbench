# GitHub 提交说明

当前仓库已完成首次推送，远程地址为：

`git@github.com:douyin-dot/job-match-workbench.git`

对应网页地址：https://github.com/douyin-dot/job-match-workbench

## 一、后续提交

打开 PowerShell，进入项目目录：

```powershell
cd "C:\Users\丁岳\Doubao\chats\2026-12-19\new-chat\job-match-workbench"
git status
git add .
git commit -m "说明本次真实修改内容"
git push
```

如果更换电脑或重新配置远程地址，可执行：

```powershell
git branch -M main
git remote add origin git@github.com:douyin-dot/job-match-workbench.git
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

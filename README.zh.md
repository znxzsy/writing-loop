# Writing Loop · 通用写作与复审

为技术指南、提案、分析文章等写作任务设计。Python 3.9 及以上，无第三方依赖。

## 五个写作动作

1. **锁定读者的问题**。先写清读者、问题、读完应记住的一句话、适用范围。拿掉背景介绍后，如果首段仍回答不了问题，先改主张。
2. **比较两种结构**。分别按读者的决策顺序和问题的因果顺序排大纲。每节只承担一个任务。删掉一节后如果不影响理解或行动，就考虑合并。
3. **让证据靠近结论**。把条件、反例和边界放在主张旁边。资料只证明能导出纯文本时，不能许诺所有文件都能迁移。缺失的事实标记为 [VERIFY]。
4. **独立审稿**。另开会话，只给读者目标、资料和正文。每条意见必须引用原文，并写出可检查的通过条件。比如把“表述不清”改成“读者能否知道图片需要手动复制”。
5. **按风险修订再封版**。先处理核心错误 P0，再处理会影响行动的遗漏 P1，最后考虑润色 P2。记录每条意见的处理理由。复审时对照上轮意见核实，再决定是否发布。

## 两分钟演示

    python3 demo.py runs/first
    python3 -m unittest discover -s tests -v

演示使用虚构资料与预设审稿意见。查看 runs/first/rounds/001 和 002 可比较两稿。每次演示使用新目录。

## 接入自己的写作流程

按 [英文说明中的命令表](README.md#start-a-real-document) 依次运行。init 建立目录，填写 brief.json 与 sources.md。outline 和 draft 输出任务说明，把作者选定的大纲和正文分别保存为 outline.md 和 draft.md。

把 review 输出交给独立读者或新模型会话。可由 Codex 起草、Gemini 复审，也可以人工完成。将返回的纯 JSON 保存为 review.json，保留任务中的 revision 值。先 freeze 保存本轮，再用 revise 生成修订任务。改完后重新 review 和 freeze，最后执行 release。

程序不会联网或自动调用模型。任务说明可能含完整正文，交给外部服务前请确认资料可以共享。工具检查版本与格式，无法认证评审人或判断事实真伪。历史意见是否解决需要人工核对。敏感文件建议放在仓库外。

## 可选的双模型自动修订

上面的手动流程完全离线。下面的命令会把资料和正文交给已登录的
Codex 与 Antigravity，可能消耗额度。请先确认内容允许外发。
需要终端可找到 codex 和 agy，只处理可信输入。

    python3 automate.py examples runs/guide-review --profile guide --max-reviews 3 --allow-model-calls

可选 guide（技术指南）、proposal（决策提案）、essay（分析文章）。
用 --model 指定 Antigravity 的模型，否则使用各 CLI 的默认模型。
输入目录中需要 brief.json、sources.md 和 outline.md。有 draft.md 时直接
审稿，缺少它时先由 Codex 起草。输出必须使用新目录，保留原稿。

每轮启动独立的 Antigravity 审查。遇到 P0 或 P1 时，由 Codex 修订并记录
修改原因，再次送审。最多审查三次（含初审，可调），每次调用默认超时
300 秒。遇到无效结果、稿件无变化或轮次耗尽时停止。请核实历史问题
是否解决，确认后手动执行以下命令生成定稿。

    python3 writing_loop.py release runs/guide-review

自动化单测使用模拟模型返回。真实模型调用依赖本机权限、登录与 CLI 版本。

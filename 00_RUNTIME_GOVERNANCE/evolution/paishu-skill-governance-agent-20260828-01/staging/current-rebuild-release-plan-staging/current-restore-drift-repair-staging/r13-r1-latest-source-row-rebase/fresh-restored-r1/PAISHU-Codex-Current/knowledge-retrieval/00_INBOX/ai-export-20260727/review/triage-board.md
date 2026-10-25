# AI 导出对话 Triage Board - 2026-07-27

## Read When

整理、筛选或复核 `AIEXP-20260727` 外部 AI 导出包时读取。

## Owner

项目助手 + Knowledge Base Architect。

## Update Trigger

人工复核分类、选择提炼对象、正式沉淀知识资产或发现敏感字段时更新。

## Validation

只引用 `indexes/sanitized-conversation-index.jsonl` 的脱敏字段；不得粘贴原始消息、账号字段、thinking 或 tool result 原文。

## 分类汇总

| 类别 | 数量 | 默认处理 |
|---|---:|---|
| Runtime / Skill / Agent 治理 | 140 | triage_pending |
| 人工复核 | 105 | triage_pending |
| 代码 / 构建 / 调试 | 15 | triage_pending |
| 内容 / Office 资产 | 2 | triage_pending |

## 复核栏

人工复核时把 `review_status` 标成 `extract_candidate`、`discard`、`hold_sensitive` 或 `needs_more_context`。

| ID | 粗分类 | 标题预览 | 消息数 | 附件 | 工具/Thinking | 建议 | 复核状态 |
|---|---|---|---:|---|---|---|---|
| AIEXP-20260727-CONV-0001 | manual_review | 无标题 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0002 | manual_review | 无标题 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0003 | manual_review | 无标题 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0004 | manual_review | 无标题 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0005 | manual_review | 无标题 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0006 | manual_review | 无标题 | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0007 | manual_review | 无标题 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0008 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0009 | manual_review | 无标题 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0010 | manual_review | 无标题 | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0011 | manual_review | 无标题 | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0012 | manual_review | 无标题 | 16 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0013 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0014 | manual_review | 无标题 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0015 | manual_review | 无标题 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0016 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0017 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0018 | manual_review | 无标题 | 3 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0019 | manual_review | 无标题 | 7 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0020 | manual_review | 无标题 | 3 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0021 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0022 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0023 | manual_review | 无标题 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0024 | manual_review | 无标题 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0025 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0026 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0027 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0028 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0029 | manual_review | 无标题 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0030 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0031 | manual_review | 无标题 | 3 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0032 | manual_review | 无标题 | 1 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0033 | manual_review | 无标题 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0034 | manual_review | 无标题 | 8 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0035 | manual_review | 无标题 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0036 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0037 | manual_review | 无标题 | 8 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0038 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0039 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0040 | manual_review | 无标题 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0041 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0042 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0043 | manual_review | 智能体架构系统 | 4 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0044 | manual_review | WeChat推文 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0045 | runtime_skill_governance | Prompt Framework: AI Communication Guide | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0046 | manual_review | Cybernetic Meditation | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0047 | content_office_assets | AI课程规划：文化馆培训方案 | 8 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0048 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0049 | manual_review | Remix of Interactive Language Learning Tutor | 1 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0050 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0051 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0052 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0053 | manual_review | Documents and templates | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0054 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0055 | manual_review | 无标题 | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0056 | manual_review | 高明表达技巧 | 8 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0057 | manual_review | AI绘画提示词专家 | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0058 | content_office_assets | 公众号文章润色指南 | 2 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0059 | runtime_skill_governance | Monica AI System Prompt Design | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0060 | runtime_skill_governance | Claude Prompt Version Update Request | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0061 | manual_review | Ultimate Expert System Framework | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0062 | runtime_skill_governance | AI Prompt Architecture Review | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0063 | runtime_skill_governance | AI Prompt Evaluation Framework | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0064 | runtime_skill_governance | Prompt药剂师 Role Definition | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0065 | manual_review | AI绘画提示词优化技巧 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0066 | runtime_skill_governance | AI Prompt Optimization Strategy | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0067 | manual_review | 智能体架构设计优化 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0068 | manual_review | AI图像生成提示词技巧 | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0069 | runtime_skill_governance | AI Video Prompt Optimization | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0070 | manual_review | AI Multi-Frame Visual Transition Framework | 6 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0071 | runtime_skill_governance | Music Video Production Prompt | 13 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0072 | manual_review | AI Portrait Generation Request | 12 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0073 | manual_review | 9:16 Screen Resolution Range | 2 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0074 | manual_review | Screen Resolution Ratio Analysis | 8 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0075 | runtime_skill_governance | AI Performance Video Generation Prompt | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0076 | manual_review | Chinese Paper Cutting Style Guide | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0077 | runtime_skill_governance | AI Role Prompt Generation | 13 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0078 | manual_review | InfiniteTalk 参数优化建议 | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0079 | manual_review | Timeless Class Emblem Design | 4 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0080 | manual_review | Nano-Banana Figure Design Concept | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0081 | manual_review | Village Awards Announcement Preview | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0082 | manual_review | Chinese Greeting | 8 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0083 | runtime_skill_governance | AI Prompt Optimization Guide | 9 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0084 | manual_review | Mac Mini 3K Display Resolution Issue | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0085 | manual_review | Workflow code completion | 8 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0086 | runtime_skill_governance | Beach portrait prompt refinement | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0087 | coding_build_debug | Pytorch tensor type mismatch error | 4 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0088 | manual_review | Photographic portrait composition techniques | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0089 | runtime_skill_governance | AI defense prompt strategies | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0090 | manual_review | Calculating points and money value | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0091 | coding_build_debug | ComfyUI video generation error | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0092 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0093 | manual_review | 无标题 | 5 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0094 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0095 | manual_review | 无标题 | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0096 | runtime_skill_governance | Sora 2 video generation prompt | 9 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0097 | runtime_skill_governance | Sora AI video prompt techniques | 11 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0098 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0099 | runtime_skill_governance | AI image generation prompt | 1 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0100 | runtime_skill_governance | Sora AI creative director prompt | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0101 | runtime_skill_governance | Video ad generation prompt | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0102 | runtime_skill_governance | AI poster design assistant | 5 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0103 | runtime_skill_governance | AI video storyboard generator | 11 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0104 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0105 | coding_build_debug | Token consumption calculation | 1 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0106 | runtime_skill_governance | 个人简介生成 | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0107 | runtime_skill_governance | Sora video first frame details | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0108 | runtime_skill_governance | Sora 2 video prompt engineering guide | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0109 | runtime_skill_governance | Sora 2 video prompt engineering workflow | 11 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0110 | runtime_skill_governance | Cinematic AI video prompt design | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0111 | coding_build_debug | Debugging error message | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0112 | runtime_skill_governance | Bilingual prompt template | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0113 | runtime_skill_governance | Weekly course schedule | 8 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0114 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0115 | coding_build_debug | Server error troubleshooting | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0116 | runtime_skill_governance | Creative character generation strategies | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0117 | runtime_skill_governance | Professional performance role prompts | 8 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0118 | coding_build_debug | 16:9 screen resolution comparison | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0119 | runtime_skill_governance | Sora 2 video prompt generator | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0120 | runtime_skill_governance | Sora 2 video prompt generation guide | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0121 | runtime_skill_governance | AI creative copywriting roles | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0122 | runtime_skill_governance | Crafting a script for everyday heroes | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0123 | runtime_skill_governance | Personalized AI agent system prompt design | 19 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0124 | runtime_skill_governance | Prompt pharmacist role upgrade to v1.0 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0125 | runtime_skill_governance | Converting files to Markdown format | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0126 | coding_build_debug | Troubleshooting an issue | 32 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0127 | runtime_skill_governance | Christopher Nolan creative director prompt | 4 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0128 | runtime_skill_governance | Guangdong AIGC short video creation campaign | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0129 | runtime_skill_governance | Four-session online livestream execution plan | 10 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0130 | runtime_skill_governance | Cinematic shot direction format | 6 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0131 | runtime_skill_governance | Reviewing agent prompt corrections | 4 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0132 | runtime_skill_governance | Prompt review and confirmation | 8 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0133 | coding_build_debug | S-ui GitHub repository review | 2 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0134 | coding_build_debug | Translation request for Chinese phrase | 58 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0135 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0136 | runtime_skill_governance | Content review request | 8 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0137 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0138 | runtime_skill_governance | Refining overall system prompt | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0139 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0140 | manual_review | 无标题 | 44 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0141 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0142 | runtime_skill_governance | Sora2视频智能体 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0143 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0144 | runtime_skill_governance | 将文件整合成知识体系 | 4 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0145 | runtime_skill_governance | 药剂师智能体升级到1.0版本 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0146 | coding_build_debug | 50条文案创作手法指令 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0147 | runtime_skill_governance | 优化百万文案生成提示词框架 | 8 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0148 | runtime_skill_governance | AIGC线上直播课程方案合成与运营手册 | 8 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0149 | runtime_skill_governance | AI影视分镜专业知识体系 | 24 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0150 | coding_build_debug | 认知狙击手：神经语言架构术 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0151 | coding_build_debug | 海明威简介 | 18 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0152 | runtime_skill_governance | 文案写作的逻辑分析框架 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0153 | runtime_skill_governance | Google Gemini 3文案策划能力复现 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0154 | coding_build_debug | File identification | 38 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0155 | runtime_skill_governance | Banana 2 Prompt图像分镜剧本生成器 | 14 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0156 | runtime_skill_governance | 广东省文化馆 | 30 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0157 | runtime_skill_governance | 招生运营与地市助教协作指南 | 16 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0158 | runtime_skill_governance | 岭南文化AIGC创意课程四套封面设计 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0159 | runtime_skill_governance | 助教运营团队培训PPT生成 | 2 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0160 | runtime_skill_governance | 微信聊天界面提示词优化 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0161 | runtime_skill_governance | AI记忆层的语义潜空间与高维认知映射 | 8 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0162 | runtime_skill_governance | Korean Manhwa prompt engineering system | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0163 | runtime_skill_governance | AIGC绘画Prompt完整指南 | 4 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0164 | runtime_skill_governance | 投标文件撰写专家Prompt整合优化 | 6 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0165 | coding_build_debug | 邪修：极端方法的快乐哲学 | 1 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0166 | runtime_skill_governance | Upgrading to version 3.0 | 6 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0167 | runtime_skill_governance | 中国大厂AI产品培训PPT内容生成 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0168 | runtime_skill_governance | 融合两个智能体Prompt | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0169 | runtime_skill_governance | 大模型低语者的特点与应用技巧 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0170 | runtime_skill_governance | 大模型低语者3.0版本合并 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0171 | runtime_skill_governance | 智能体Prompt优化升级 | 2 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0172 | manual_review | Greeting | 8 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0173 | manual_review | 提词器详细描述规范优化 | 16 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0174 | runtime_skill_governance | 助教群运营话术模版 | 12 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0175 | manual_review | AI时代的视频创作分享会 | 12 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0176 | runtime_skill_governance | 导出AI视频提示词系统中英文版本 | 6 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0177 | runtime_skill_governance | 识别AI合成图片的方法 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0178 | runtime_skill_governance | 岭南元素AI视频内容创意 | 8 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0179 | runtime_skill_governance | Kling AI 2.6 粒子化转场提示词生成器 | 4 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0180 | runtime_skill_governance | AI视频特效转场提示词融合架构 | 6 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0181 | runtime_skill_governance | AI长视频分镜一致性的工程化方案 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0182 | runtime_skill_governance | 小红书INS台账风格提示词生成器 | 4 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0183 | runtime_skill_governance | 小红书台账风格提示词生成器 | 6 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0184 | runtime_skill_governance | 模版化生成绘画智能体修改 | 22 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0185 | runtime_skill_governance | 风蚀数字侵蚀提示词生成器 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0186 | runtime_skill_governance | Greeting | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0187 | runtime_skill_governance | 奈良美智画作分析与创作提示词 | 14 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0188 | runtime_skill_governance | 广东文化主题曲创作 | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0189 | runtime_skill_governance | 优化图生视频破壁师的系统提示词 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0190 | runtime_skill_governance | Visual dimension wall-breaking artist system | 6 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0191 | runtime_skill_governance | Sora 2创意总监提示词优化编译 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0192 | runtime_skill_governance | 神经编译器：意图解析与指令优化 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0193 | runtime_skill_governance | 精简智能体提示词 | 10 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0194 | runtime_skill_governance | 合并多个智能体提示词 | 8 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0195 | runtime_skill_governance | 封面生成智能体系统提示词设计 | 6 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0196 | runtime_skill_governance | 超级个体品牌简介创作 | 8 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0197 | runtime_skill_governance | AI绘画美学公式化课程大纲 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0198 | runtime_skill_governance | 国漫3D风格分镜提词器生成 | 22 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0199 | runtime_skill_governance | 提示词能力和结构评估 | 2 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0200 | runtime_skill_governance | 生成智能体提示词 | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0201 | runtime_skill_governance | 20个营销创意团队智能体提示词 | 20 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0202 | runtime_skill_governance | 知识IP智能体 | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0203 | runtime_skill_governance | Agent Skill 生成提示词设计 | 4 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0204 | runtime_skill_governance | 压缩提示词字符数 | 4 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0205 | runtime_skill_governance | Agent Skill架构师 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0206 | runtime_skill_governance | 为股票分析提示词添加防幻觉机制 | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0207 | coding_build_debug | 生成39个AI角色描述 | 10 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0208 | runtime_skill_governance | 防幻觉专家系统提示词设计 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0209 | runtime_skill_governance | 曾宪泽的AI专家档案 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0210 | runtime_skill_governance | 智能体生成标准JSON长图提示词 | 8 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0211 | runtime_skill_governance | 融合两个智能体提示词 | 32 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0212 | runtime_skill_governance | 无标题 | 2 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0213 | runtime_skill_governance | 多Agent工作流设计与步骤规划 | 6 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0214 | manual_review | 无标题 | 6 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0215 | runtime_skill_governance | 摄影师Agent系统提示词设计 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0216 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0217 | runtime_skill_governance | Skill 工厂 | 184 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0218 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0219 | runtime_skill_governance | AI平权文章推文写作 | 10 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0220 | runtime_skill_governance | 从美术到编程再到电商CTO的职业蜕变 | 6 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0221 | runtime_skill_governance | 修改PAISHU牛逼ultra的Prompt | 10 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0222 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0223 | runtime_skill_governance | 教程转换为公众号推文 | 4 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0224 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0225 | manual_review | 无标题 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0226 | runtime_skill_governance | AI迭代时代的创作者困境与机遇 | 4 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0227 | manual_review | 无标题 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0228 | runtime_skill_governance | PAISHU牛逼ultra智体系统介绍 | 6 | yes | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0229 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0230 | runtime_skill_governance | 通用版AIGC培训课程文件 | 18 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0231 | runtime_skill_governance | 喵药师奶茶产品详情页生成 | 10 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0232 | runtime_skill_governance | 跨学科研究分析智能体 | 4 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0233 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0234 | runtime_skill_governance | Building a skill-creator framework | 2 | no | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0235 | runtime_skill_governance | Skill Two | 36 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0236 | runtime_skill_governance | 即梦Seedance 2.0系统提示词 | 28 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0237 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0238 | runtime_skill_governance | 将PDF内容转化为专业手册 | 2 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0239 | runtime_skill_governance | 与主持人的对话 | 8 | no | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0240 | runtime_skill_governance | 总观效应与宇航员的宇宙顿悟 | 6 | no | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0241 | runtime_skill_governance | 字节 Seedance 2.0 介绍 | 6 | no | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0242 | runtime_skill_governance | AI领域的"龙虾"梗解释 | 17 | no | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0243 | manual_review | 无标题 | 8 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0244 | runtime_skill_governance | Antigravity角色生成框架 | 18 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0245 | runtime_skill_governance | Skill大师 | 47 | yes | tool | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0246 | runtime_skill_governance | 文档内容评价 | 21 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0247 | runtime_skill_governance | 写一篇关于Skill的文章 | 6 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0248 | runtime_skill_governance | 深度阅读与文章完成 | 6 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0249 | runtime_skill_governance | 智能体系统提示词生成 | 12 | no | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0250 | runtime_skill_governance | 升级2024年智能体提示词 | 2 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0251 | runtime_skill_governance | AI入侵大脑的未来想象 | 4 | no | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0252 | manual_review | 无标题 | 31 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0253 | runtime_skill_governance | Prompt升级优化诊断 | 4 | no | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0254 | runtime_skill_governance | AI开发合伙人合同 | 8 | no | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0255 | manual_review | 无标题 | 0 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0256 | manual_review | 无标题 | 2 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0257 | runtime_skill_governance | 系统状态检查 | 16 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0258 | runtime_skill_governance | 将《超级符号就是超级创意》转化为生产力Skill | 3 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0259 | runtime_skill_governance | 方案审查与反馈 | 19 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0260 | manual_review | 无标题 | 8 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0261 | manual_review | 无标题 | 4 | no | no | 人工筛选后提炼 | triage_pending |
| AIEXP-20260727-CONV-0262 | runtime_skill_governance | 写作技能Skill | 6 | yes | tool,thinking | 人工筛选后提炼 | triage_pending |

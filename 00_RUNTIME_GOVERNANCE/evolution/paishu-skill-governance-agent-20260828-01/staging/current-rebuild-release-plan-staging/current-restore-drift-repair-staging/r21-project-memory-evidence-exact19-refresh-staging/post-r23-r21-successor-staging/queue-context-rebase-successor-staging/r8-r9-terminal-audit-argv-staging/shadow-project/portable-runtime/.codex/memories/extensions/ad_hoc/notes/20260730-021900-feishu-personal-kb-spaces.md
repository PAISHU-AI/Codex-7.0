# 飞书个人知识库空间绑定

created_at: 2026-07-30T02:19:00+08:00
source: user explicit instruction in Codex task
scope: global preference for Codex + Feishu CLI integration

用户明确指定以下飞书知识库均为其个人知识库；以后在 Codex 上连接飞书进行专用读取、写入知识库时，默认将这些 Wiki Space 视为 PAISHU 的个人知识库范围，除非用户另行指定目标或排除范围。

- 哇啊AI知识库
  - url: https://dqgveyf1gam.feishu.cn/wiki/space/7436082351811182593?ccm_open_type=lark_wiki_spaceLink&open_tab_from=wiki_home
  - space_id: 7436082351811182593
- 创意艺术知识库
  - url: https://dqgveyf1gam.feishu.cn/wiki/space/7585806065183263684?ccm_open_type=lark_wiki_spaceLink&open_tab_from=wiki_home
  - space_id: 7585806065183263684
- 全系AI知识库
  - url: https://dqgveyf1gam.feishu.cn/wiki/space/7396157761427275778?ccm_open_type=lark_wiki_spaceLink&open_tab_from=wiki_home
  - space_id: 7396157761427275778
- Codex｜飞书CLI写入知识库
  - url: https://dqgveyf1gam.feishu.cn/wiki/space/7668134197923466530?ccm_open_type=lark_wiki_spaceLink&open_tab_from=wiki_home
  - space_id: 7668134197923466530

Operational rule:
- Reads: allowed when the user asks to search or read personal Feishu knowledge, bounded to the requested topic/range.
- Writes: require explicit target/action confirmation; default write target should be `Codex｜飞书CLI写入知识库` when the user asks Codex to write back into Feishu but does not name another one of the four spaces.
- Never broadly scan all spaces or private Feishu content without a bounded user request.
- Do not store Feishu tokens, secrets, or private account credentials in memory.

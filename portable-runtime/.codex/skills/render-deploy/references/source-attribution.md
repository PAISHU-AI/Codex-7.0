# render-deploy 来源与许可审查记录

原有 21 个文件中，仅安装引导段落与可见修改声明为新 PAISHU 贡献，其余对应固定官方字节。旧未知安装文字已被完全替换，不追溯授予其权利。新贡献仅受 `references/paishu-contribution-license.txt` 中按段落 SHA 限定的 MIT 约束。
本页为新增的 PAISHU 原创证据记录，不属于原上游文件；
新增记录和贡献文件不宣称为官方原始字节，不证明历史安装起点。

- 固定官方来源：https://github.com/openai/skills/tree/49f948faa9258a0c61caceaf225e179651397431/skills/.curated/render-deploy/
- 固定提交：`49f948faa9258a0c61caceaf225e179651397431`。
- 本地子树：`portable-runtime/.codex/skills/render-deploy`。
- `LICENSE.txt`：SHA-256 `4dd13869245e356246a5b770723247bbb80a8f07a181d1d3d873a1734297cdb9`，完整上游法律文本和原版权声明保留。
- 本记录形成时的适用文件库存摘要 SHA-256：`acc9cf331c66506a2eb7b0f607dd92ad79ff64e9d5deacd4a9dca4a5ebb1b9c0`。
- 摘要算法：按相对 path 排序，逐行含 path、sha256、size；UTF-8 JSON，
  ensure_ascii=false、sort_keys=true、separators=(逗号,冒号)，不附换行。
  库存包括已明确的新贡献旁文件，不包括本页自身。

| 适用本地文件 | SHA-256 | 字节数 |
|---|---|---|
| `LICENSE.txt` | `4dd13869245e356246a5b770723247bbb80a8f07a181d1d3d873a1734297cdb9` | 10776 |
| `SKILL.md` | `8ef712a47a264f5617cc121f05b0f00c57f2306daa09ec9d9a2803e4248b7847` | 18379 |
| `agents/openai.yaml` | `9d14eae8aad5f2e02112f1003e823df2da2b5b5df626fae4439f44349f59d291` | 480 |
| `assets/docker.yaml` | `3fd98d72fc490df5c2a57ee5ddb3997347d31ea72ac68035f6442e787a19e091` | 1398 |
| `assets/go-api.yaml` | `fed7f5f2f59dc98cfc505533177d7b35dd3a993e6a93d0a6be1fae59a676af0b` | 848 |
| `assets/nextjs-postgres.yaml` | `0c3d482632b88c0e5f3dc620d32b06216b356205b1fd988f69b6fc69ee41d2d3` | 870 |
| `assets/node-express.yaml` | `1785a380074f7439e983f0cd50381559fd804a76c56f8d2da7d988a30ac8b519` | 619 |
| `assets/python-django.yaml` | `ce9e540e8cff7171557223044f61a83a058f0012831d07f99750cac70a4e236c` | 2538 |
| `assets/render-small.svg` | `27cc74f766850724ac4a01bda8fb4a765a997522cdf5b93748e2e0c546193623` | 553 |
| `assets/render.png` | `becffed2fbc78e10cf25fb7837299b30bed33764bdd1ba521d7b6bd4e9167693` | 911 |
| `assets/static-site.yaml` | `d0a7df7c7a987049ec3609c28f1fdeef8e2e01f534c64372c6079746df286ac1` | 1352 |
| `references/blueprint-spec.md` | `52cdb41c930c22ec5578c2e56cef33ffbba910ef6c72de57965908be7ec54139` | 16013 |
| `references/codebase-analysis.md` | `54c4fe84ae50a4b358f7c9048dfcd68f9eddd88ddfbe24c50b4be7949dc9f6a7` | 2300 |
| `references/configuration-guide.md` | `f0bdee2c78db76066e797139b1ee1230cf277192e8fbe9c42d277e82bef2ec40` | 11735 |
| `references/deployment-details.md` | `fa6aa90a707494fcc9438b65829ef4891b9ed03c1cf69d6323fbd997b1f6782a` | 5345 |
| `references/direct-creation.md` | `3b148def3c12061582229599616b680f57972c86a8782e22a765cf261ec80adc` | 2786 |
| `references/error-patterns.md` | `b5556cdd3ba832e8f33602cf207cd80872df9c89ed17fe92129a56903176675b` | 833 |
| `references/paishu-contribution-license.txt` | `987c8fdc5cfe566b03dc13502c40a2a82f2284f655f4c59c3430547de51a556f` | 1835 |
| `references/post-deploy-checks.md` | `bd1e3e24abe6c9eb63164ac8ada9b285ceaffbd1722f58bbc1d3d94af4c59911` | 1025 |
| `references/runtimes.md` | `285b66f9fbb7b20195be80d3bc91bdfc82944c779debbffad85f08ba338b414f` | 9849 |
| `references/service-types.md` | `459590bed5b5600f155f8a9d39c7ca3a32e307270e58d636b30e7b25e6ca4e64` | 11338 |
| `references/troubleshooting-basics.md` | `f999b13fc56ff62ccf6eec593d0e4cee94e52dec27a815e40d68532bf558a4ca` | 1361 |

本记录的 reviewed 仅覆盖上述本地文件的来源表达、适用许可与归属审查。
不涵盖外部库实际运行、第三方依赖安装、服务账号、资源权限或部署。
Apache 许可不授予商标；logo/图标独立权利不自动包含在此接受范围。
不把上游版权改为 PAISHU，不授权旧未知 wrapper，也不是整包公开分发批准。

## 本页新增记录的许可

下列 MIT 仅覆盖本页新增的 PAISHU 证据记录文字。
原上游与独立贡献部分仍分别保留其原声明和适用许可。

```text
MIT License

Copyright (c) 2026 PAISHU

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

<!-- PAISHU_META created_at=2026-10-04T05:01:16.074462+00:00 updated_at=2026-10-04T05:01:16.074462+00:00 last_verified_at=2026-10-04T05:01:16.074462+00:00 authority_scope=portable source_hash=sha256:acc9cf331c66506a2eb7b0f607dd92ad79ff64e9d5deacd4a9dca4a5ebb1b9c0 freshness_status=current supersedes=none superseded_by=none -->

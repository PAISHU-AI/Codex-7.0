# 创意内容生产

**Skill：**`creative-content-production`　**版本：**`1.0.0`　**语言：**简体中文

一个主要任务：保持已确认的内容核心与底线，寻找有价值的新可能，并发展为用户所需的作品。四种输出按需选用：文字内容、视频脚本、图片生成提示词、视频生成提示词；同一概念可联动，不要求每次全做。

> 创意不是为了不同而不同，而是寻找有价值的新可能；执行门不是消灭冒险，而是决定什么值得以多大代价继续探索。

## 使用

解压后保留整个`creative-content-production/`目录，入口为[SKILL.md](SKILL.md)。将此目录交给宿主实际支持的Skills加载方式；是否支持直接导入ZIP、安装路径和权限由宿主决定，本包未进行任何特定宿主导入测试。

不支持Skill加载但允许读取本地文件的助手，可以明确让其读取入口及路由到的参考文件；这只是使用工作协议，不等于获得工具、账户或系统权限。不要只复制入口后丢掉其依赖参考。

### 目标驱动示例

```text
使用「创意内容生产」Skill。核心：尊重个人节奏；产品为普通纸质记录本，不作效率排名。
目标驱动，给三个机制不同的方向，选择一个写成30秒单场景分镜，并提供逐镜头图片和视频生成提示词。
只要中文文本，模型未指定，不实际出图或生成视频。
```

### 探索驱动示例

```text
使用「创意内容生产」Skill。核心：帮助人们发现日常被忽略的细节。
探索驱动，给五种机制不同的图片创意方向，每个提供可用图片生成提示词。
不要用低预算提前淘汰概念，但说明最小验证方式；只要文字，不指定模型。
```

只要一条成品提示词时直接说明，Skill会缩减外显流程。品牌核心、目标图或模型能力缺失时，会限定交付范围，不编造已读材料或生成结果。

## 资源

[核心与门](references/core-and-gates.md)、[创意机制](references/creative-methods.md)、[文字内容](references/text-content.md)、[视频脚本](references/video-script.md)、[图片提示词](references/image-prompt.md)、[视频提示词](references/video-prompt.md)、[一致性](references/continuity.md)、[验证修订](references/review-and-repair.md)、[平台适配](references/platform-adaptation.md)按需读取。

[输入模板](assets/brief-template.md)、[交付模板](assets/deliverable-templates.md)、[一致性模板](assets/continuity-template.md)可裁剪使用。完整文字示例见[案例](references/examples.md)和[机读示例](assets/example-bundle.json)。本包没有真实图片、视频或用户资产。

[来源](references/sources.md)记录用户决定、原协议摘要及官方文档范围；[变更记录](CHANGELOG.md)说明旧协议到本Skill的取舍。

## 验证与依赖

创作规则和模板无程序依赖。可选维护工具需Python 3.10+，仅标准库，无需安装第三方包；在Skill根目录运行：

```bash
python -B scripts/check_skill.py .
python -B -m unittest discover -s tests -v
```

第一条只读检查格式、引用、场景字段、时间线与MANIFEST，返回JSON，成功退出0，检查失败退出1；命令参数错误由argparse退出2。第二条只测试校验程序。两者都不运行生成工具或模型，也不发送网络请求。

校验器只支持本包frontmatter的保守子集：ASCII裸值name、双引号description、metadata字符串映射；不是通用YAML解析器或官方skills-ref。若自行改用其它合法YAML表达，请扩展并测试校验器或使用宿主实际认可的验证方式，不据本工具失败断言通用格式非法。

[33个行为场景](evals/behavior-cases.json)两组执行状态均为not_run；需按[评估说明](evals/README.md)在独立环境运行。实际图片/视频生成和宿主导入未执行。完整记录见[验证报告](VALIDATION_REPORT.md)。

## 修改与散列

保留原包，在新工作副本修改。编辑时可以暂用`python -B scripts/check_skill.py . --skip-manifest`检查非散列项，发行验收不得跳过manifest。

重新发行前更新版本、变更与验证报告，运行测试，再按下述确定性方法重建清单。该操作只适用于你明确授权修改的工作副本，不作为未知包可信度证明：

```python
from pathlib import Path
import hashlib, json
root = Path.cwd()
files = {}
for p in sorted(root.rglob('*')):
    if p.is_symlink():
        raise SystemExit(f'拒绝符号链接: {p}')
    if p.is_file() and p.name != 'MANIFEST.json':
        b = p.read_bytes()
        files[p.relative_to(root).as_posix()] = {
            'bytes': len(b), 'sha256': hashlib.sha256(b).hexdigest()
        }
(root / 'MANIFEST.json').write_text(
    json.dumps({'schema_version': '1.0.0', 'files': files}, ensure_ascii=False, indent=2) + '\n',
    encoding='utf-8'
)
```

重新生成清单会建立新基线，不证明修改安全。SHA-256与CRC用于检查完整性，不是数字签名，也不是领域效果认证。ZIP包含单个同名顶层目录；不要将源目录中的旧ZIP、缓存、私钥或私人素材一并打包。

## 限制

本包为通用格式候选包，不宣称全平台导入兼容。平台未指定时提供模型无关自然语言，不保证各模型生成等效；原生负面字段、seed、参考/首尾帧、音频等使用前核查。

纯提示词请求不触发生成。实际生成必须具备工具与用户授权；文字小样不等于媒体成品。未验证的新颖性、效果、角色一致性或产品保真不作保证。不含独立系统提示词文件，也不安装或发布到用户账户。

## v1.1.0 视频约定

视频创作目标统一为10–30秒：10秒起步，30秒封顶。少于10秒时先设计10秒源片，必要时后期裁切；超过30秒时拆成多条/章节或收敛为30秒。使用参考素材的视频提示词以 `@素材1`、`@素材2` 等稳定别名绑定真实素材；别名必须映射到实际可读素材或宿主真实附件引用，不能把字符串本身当作文件。

## v2.0.0 专业生产架构

2.0 将本 Skill 从“创意方向生成器”升级为“创意内容生产系统”。默认在用户要求成品时直接生产，不停在概念列表。

架构为：核心契约 → Creative DNA → 专业生产器（文字 / 图片Prompt / 10–30秒视频脚本 / 视频Prompt）→ `@素材` 与连续性锁定 → 成品验收 → 定向修订。

图片与视频共用 `@素材N` 创作层别名；别名必须映射到实际可读、获授权的真实素材。视频最终成片执行10–30秒协议，具体模型能力另行核查。

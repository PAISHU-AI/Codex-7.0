# Post-Delivery Memory Update: PPTX-PDF-HTML 与审查修复专项 skill 包

Read When: Before continuing or auditing this delivered work.
Owner: Project assistant.
Update Trigger: The deliverable changes, is superseded, moved, or invalidated.
Validation: Re-run or re-check the validation items below.

## Timestamp

20260711-220607

## Summary

打包 owner-private 专项 skill 包，包含 PPTX/PDF/HTML deck 生产链、审查诊断/安装/修复链、yonghu-preferences、项目使用规则、governance manifests 和安全安装/验证脚本。

## Deliverables

- output/asset-packs/specialized/20260711/PAI-Deck-Audit-Repair-Skill-System-20260711.zip

## Validation

- shasum -a 256 -c CHECKSUMS.txt; unzip -t; install_specialized_skill_system.py --dry-run; verify_specialized_skill_system.py => ok

## Durable Memory

专项 skill 包可以按能力域抽取 portable-runtime skills，并随包携带 yonghu-preferences、PPT hook、内容知识门禁、asset-pack operator 规则、governance manifests、安全 dry-run/apply 安装器；OpenAI bundled/plugin skills such as presentations/pdf 不作为 portable user skills 打包。

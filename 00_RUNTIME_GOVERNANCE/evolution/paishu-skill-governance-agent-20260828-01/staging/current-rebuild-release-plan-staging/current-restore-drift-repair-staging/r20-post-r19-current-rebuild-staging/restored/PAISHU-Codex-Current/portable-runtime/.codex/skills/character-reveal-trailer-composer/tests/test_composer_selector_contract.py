from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path


SKILL_ROOT = Path(__file__).resolve().parents[1]
CRT_REFERENCE = SKILL_ROOT / "references" / "crt-composer-v2.md"
IEN_REFERENCE = SKILL_ROOT / "references" / "ien-composer-v1.md"
SKILL_ENTRY = SKILL_ROOT / "SKILL.md"
OPENAI_YAML = SKILL_ROOT / "agents" / "openai.yaml"
SOURCE_ATTRIBUTION = SKILL_ROOT / "references" / "source-attribution.md"
EVALS = SKILL_ROOT / "evals" / "forward-cases.json"

FROZEN_IEN_SHA256 = (
    "a589a18f1290709aeb4cc2045b7fac2f9be5a8717955b10635ed1282e4db0680"
)
IEN_SOURCE_SHA256 = (
    "2a1885538c4fed6ee8375a4867654c6cc5fa5e1f025af43471051e750997e792"
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


class ComposerSelectorContractTests(unittest.TestCase):
    def test_frozen_ien_contract_is_byte_identical(self) -> None:
        digest = hashlib.sha256(IEN_REFERENCE.read_bytes()).hexdigest()
        self.assertEqual(digest, FROZEN_IEN_SHA256)

    def test_entrypoint_exposes_one_selector_and_lazy_branch_loading(self) -> None:
        entry = read(SKILL_ENTRY)
        self.assertIn('version: "3.3.0"', entry)
        self.assertIn("COMPOSER_SELECTOR", entry)
        self.assertIn("A. 角色揭幕预告片（CRT）", entry)
        self.assertIn("B. 沉浸式体验叙述（IEN）", entry)
        self.assertIn("COMPOSER=CRT", entry)
        self.assertIn("COMPOSER=IEN", entry)
        self.assertIn("只问这一个选择问题", entry)
        self.assertIn("只读取所选分支", entry)
        self.assertIn("references/crt-composer-v2.md", entry)
        self.assertIn("references/ien-composer-v1.md", entry)
        self.assertIn("TEXT_MODE=NONE", entry)
        self.assertIn("CRT_TEXT_MODE=NATIVE", entry)
        self.assertIn("CRT_TEXT_MODE=POST", entry)
        self.assertIn("CRT_TEXT_MODE=MINIMAL", entry)

    def test_crt_defaults_to_native_typography_with_original_text_slots(self) -> None:
        crt = read(CRT_REFERENCE)
        required = [
            "CRT_TEXT_MODE=NATIVE",
            "CRT_TEXT_MODE=POST",
            "CRT_TEXT_MODE=MINIMAL",
            "NATIVE ON-SCREEN TEXT: ENABLED",
            "STATUS_TEXT_1",
            "STATUS_TEXT_2",
            "INTERSTITIAL_TEXT_1...N",
            "CHARACTER_ID",
            "PRODUCT_ID",
            "动作与 Typography 交替",
            "EXACT COPY",
        ]
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, crt)

        forbidden = ["CRT_TEXT_MODE=POST` is the default", "rendered Cut slot is `IDENTITY_HOLD`"]
        for marker in forbidden:
            with self.subTest(marker=marker):
                self.assertNotIn(marker, crt)

    def test_crt_native_typography_has_complete_aesthetic_spec(self) -> None:
        crt = read(CRT_REFERENCE)
        required = [
            "EXACT COPY",
            "用途/层级",
            "字体类别",
            "字重",
            "主标题 8–12%",
            "副标题 3–5%",
            "微标 1.8–2.5%",
            "Hex",
            "对比",
            "对齐",
            "字距",
            "≥6%安全边距",
            "最大行数",
            "入场",
            "hold",
            "退场",
            "色块",
            "线条/纹理",
            "剪辑动作",
            "不得只写“高级字体”",
            "乱码",
            "伪字",
            "随机字母",
            "近似 Logo",
        ]
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, crt)

    def test_crt_native_copy_limits_and_mode_specific_allocation(self) -> None:
        crt = read(CRT_REFERENCE)
        required = [
            "中间文字卡",
            "2–8个汉字",
            "单行",
            "身份/产品名不超过8个汉字",
            "Slogan/宣言主句不超过12个汉字",
            "说明副句不超过18个汉字",
            "最多2行",
            "必要专名超过限制",
            "唯一主标题",
            "MODE_IP",
            "角色名",
            "每日宣言",
            "系列名",
            "MODE_PRODUCT",
            "产品名",
            "Slogan",
            "广告文案",
            "计入 Seedance Prompt 字符数",
        ]
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, crt)

    def test_crt_native_is_not_continuous_subtitling(self) -> None:
        crt = read(CRT_REFERENCE)
        for marker in [
            "对白字幕",
            "旁白字幕",
            "底部持续字幕",
            "逐字/karaoke字幕",
            "长篇说明滚动",
            "事件驱动的有字图形节拍",
        ]:
            with self.subTest(marker=marker):
                self.assertIn(marker, crt)

    def test_crt_post_remains_explicit_no_glyph_fallback(self) -> None:
        crt = read(CRT_REFERENCE)
        for marker in [
            "explicit `CRT_TEXT_MODE=POST`",
            "NATIVE ON-SCREEN TEXT: NONE",
            "【后期文字包装清单】",
            "代码块外",
            "不计入 Seedance Prompt 字符数",
        ]:
            with self.subTest(marker=marker):
                self.assertIn(marker, crt)

    def test_crt_minimal_native_text_is_explicit_and_strictly_bounded(self) -> None:
        crt = read(CRT_REFERENCE)
        required = [
            "15s: at most 1",
            "20s: at most 2",
            "25s: at most 2",
            "30s: at most 3",
            "2–4个汉字",
            "0.4–0.8秒",
            "0.8–1.2秒",
            "完整姓名超过4个汉字",
            "完整句",
            "字幕转写",
            "长 Slogan",
            "副标题",
            "产品说明",
            "品牌 Logo",
            "计入出现次数",
        ]
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, crt)
        self.assertIn("no `CRT_TEXT_MODE=FULL`", crt)
        self.assertIn("`CRT_TEXT_MODE=NATIVE_FULL`", crt)
        self.assertNotIn("enable `CRT_TEXT_MODE=FULL`", crt)
        self.assertNotIn("enable `CRT_TEXT_MODE=NATIVE_FULL`", crt)

    def test_crt_preserves_modes_cut_totals_and_reveal_semantics(self) -> None:
        crt = read(CRT_REFERENCE)
        required = [
            "MODE_IP",
            "MODE_PRODUCT",
            "15s | 13",
            "20s | 17",
            "25s | 21",
            "30s | 25",
            "SECOND_CHARACTER_REVEAL",
            "product_or_prop",
            "scene_1",
            "HERO_RESOLVE",
            "身份/产品揭晓",
        ]
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, crt)

    def test_crt_output_and_review_keep_native_copy_inside_prompt(self) -> None:
        crt = read(CRT_REFERENCE)
        for marker in [
            "CRT_TEXT_MODE: NATIVE",
            "NATIVE ON-SCREEN TEXT: ENABLED",
            "STATUS_TEXT_1",
            "STATUS_TEXT_2",
            "INTERSTITIAL_TEXT",
            "CHARACTER_ID / PRODUCT_ID",
            "每个文字 Cut",
            "所有 NATIVE 文字",
            "字符数",
            "C4 原生文字渲染铁律",
        ]:
            with self.subTest(marker=marker):
                self.assertIn(marker, crt)

    def test_conflicting_explicit_selectors_return_to_single_choice(self) -> None:
        entry = read(SKILL_ENTRY)
        self.assertIn(
            "同时出现 `COMPOSER=CRT` 与 `COMPOSER=IEN`",
            entry,
        )
        self.assertIn("按未选择处理", entry)

    def test_ien_contract_preserves_required_invariants(self) -> None:
        ien = read(IEN_REFERENCE)
        required = [
            "期待 ANTICIPATION",
            "靠近 APPROACH",
            "感官爆破 SENSORY PEAK",
            "回味 AFTERTASTE",
            "视觉(Visual)",
            "听觉(Auditory)",
            "嗅觉暗示(Olfactory Cue)",
            "味觉暗示(Gustatory Cue)",
            "触觉(Tactile)",
            "五项权重之和须为100",
            "POV_COUNT",
            "image_role_map",
            "15s | 13",
            "20s | 17",
            "25s | 21",
            "30s | 25",
            "C1 身份权威铁律",
            "C8 反串模铁律",
            "Idle:",
            "Processing:",
            "Review:",
            "Exception:",
            "单个可复制投喂的中文 Prompt 代码块",
            "重定义一个既有中段动作槽位",
            "不得新增 Cut",
            "scripts/count_prompt_chars.py",
        ]
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, ien)

    def test_ien_defaults_to_no_generated_on_screen_text(self) -> None:
        ien = read(IEN_REFERENCE)
        required = [
            "TEXT_MODE=NONE",
            "TEXT_MODE=MINIMAL",
            "ON-SCREEN TEXT: NONE",
            "SENSORY_SUSPENSE",
            "TEXTURE_BRIDGE",
            "SENSORY_ECHO",
            "SILENCE_BEAT",
            "对白字幕",
            "旁白字幕",
            "底部字幕",
            "逐字字幕",
            "剪映",
        ]
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, ien)

        forbidden = [
            "`STATUS_TEXT_1`: first sensory-synesthesia sentence",
            "SENSORY_WORLD -> DETAIL_CLOSEUP -> INTERSTITIAL_01",
            "Every typography field contains actual generated or user-supplied text",
        ]
        for marker in forbidden:
            with self.subTest(marker=marker):
                self.assertNotIn(marker, ien)

    def test_ien_minimal_text_is_explicit_bounded_and_has_no_full_mode(self) -> None:
        ien = read(IEN_REFERENCE)
        required = [
            "15s: at most 1",
            "20s: at most 2",
            "25s: at most 2",
            "30s: at most 3",
            "2–4个汉字",
            "0.4–0.8秒",
            "完整句",
            "Slogan",
            "身份卡",
            "计入画面文字出现次数",
        ]
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, ien)
        self.assertNotIn("TEXT_MODE=FULL", ien)

    def test_ien_text_mode_is_wired_through_workflow_qa_and_output(self) -> None:
        ien = read(IEN_REFERENCE)
        required = [
            "sensory direction engine",
            "C4 画面文字克制铁律",
            "verify ledger, fixed Cuts, arc, image authority, subject ownership, TEXT_MODE",
            "COMPOSER: IEN / TEXT_MODE / SUBJECT",
            "NONE does not generate sensory copy",
        ]
        for marker in required:
            with self.subTest(marker=marker):
                self.assertIn(marker, ien)

    def test_ien_cut_totals_and_selector_remain_unchanged(self) -> None:
        ien = read(IEN_REFERENCE)
        entry = read(SKILL_ENTRY)
        for marker in ["15s | 13", "20s | 17", "25s | 21", "30s | 25"]:
            with self.subTest(marker=marker):
                self.assertIn(marker, ien)
        self.assertIn("A. 角色揭幕预告片（CRT）", entry)
        self.assertIn("B. 沉浸式体验叙述（IEN）", entry)

    def test_ui_metadata_and_evals_reach_both_branches(self) -> None:
        yaml_text = read(OPENAI_YAML)
        self.assertIn('display_name: "创意视频双提词器"', yaml_text)
        self.assertIn("$character-reveal-trailer-composer", yaml_text)
        self.assertIn("allow_implicit_invocation: true", yaml_text)

        cases = json.loads(read(EVALS))
        ids = {case["id"] for case in cases}
        self.assertTrue(
            {
                "selector-only-asks-one-question",
                "ien-direct-sensory-experience",
                "ien-two-pov-reuses-middle-slot",
                "crt-direct-regression",
                "crt-native-default-renders-complete-copy",
                "crt-post-explicit-keeps-copy-outside-seedance",
                "crt-minimal-text-explicit-20s",
                "generic-video-request-does-not-match",
            }.issubset(ids)
        )

    def test_both_user_sources_are_attributed(self) -> None:
        attribution = read(SOURCE_ATTRIBUTION)
        self.assertIn("CRT-Composer v2.0", attribution)
        self.assertIn("IEN-Composer v1.0", attribution)
        self.assertIn(IEN_SOURCE_SHA256, attribution)
        self.assertIn("Version 3.3.0", attribution)
        self.assertIn("CRT_TEXT_MODE=NATIVE", attribution)


if __name__ == "__main__":
    unittest.main()

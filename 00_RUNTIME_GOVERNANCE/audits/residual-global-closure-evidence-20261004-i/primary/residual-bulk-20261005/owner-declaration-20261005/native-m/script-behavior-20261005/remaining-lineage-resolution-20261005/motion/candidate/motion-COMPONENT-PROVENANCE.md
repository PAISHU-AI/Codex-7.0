# Limited verified Motion component provenance

Scope: the 185 Framer Motion source modules associated with the adjacent `motion.min.js` by its retained Source Map v3 locator. This is component evidence, not a licence for the entire PAISHU PPT Skill, independent additions, other assets, or public package redistribution.

- Adjacent component: `motion.min.js`, SHA-256 `45615c1e7639fb9828942d0689c897e745690b0f6df13022223c9409fc01557c`.
- Retained fixed map: https://cdn.jsdelivr.net/sm/d5d4bfa5a3f292edc74ce2b856e25f03ebbfa4c4c22aa37e3f75ca1dabe374b0.map
- Map SHA-256: `f2a1928829c22b96c2a752ab4b9a06c6d628b0f4d7643b54d6c3ffbc22cf9f1f`; file locator `/npm/motion@11.11.17/dist/es/motion/lib/index.mjs/+esm`.
- Fixed motion package metadata: https://registry.npmjs.org/motion/11.11.17
- Fixed Framer Motion package metadata: https://registry.npmjs.org/framer-motion/11.11.17

Both official npm archives passed the registry SHA-512 integrity checks. All 185 module texts embedded in the fixed map are byte-identical to their members in both fixed archives. The local bundle retains the exact jsDelivr header and map locator. The 13,140 VLQ mapping points were decoded against actual generated UTF-16 positions and original source positions; bounds are valid. Of 12,849 token-start observations, 6,103 are exactly equal. Minified identifiers differ, and the bundle was not independently regenerated. Mapping positions do not turn each generated interval into an independently reproduced original expression.

## Original licence and excluded scope

`motion.LICENSE.md` reproduces the complete original motion@11.11.17 MIT notice, including its Markdown-linked Framer copyright; `framer-motion.LICENSE.md` reproduces the distinct complete original Framer Motion notice. Both identify Copyright (c) 2018 Framer B.V.; their original bytes are preserved separately. The enclosing Skill licence and all other copyright notices remain unchanged.

Only these identified upstream modules and original notices are covered by this provenance record. Unmapped/minifier-generated glue and export scaffolding have not been independently rebuilt. Dependencies or peers declared in package metadata do not prove that their modules or exact versions are embedded in this file. The map lists no separate tslib, React, React DOM or emotion source modules; that observation is not a claim that every dependency elsewhere in the Skill is absent or licensed.

## Fixed package identities

- `motion@11.11.17`: archive SHA-256 `6365ed714204a7b5d4c788e30fb3e5d5ed7a1d56200c3671cb4de8c976dcd455`, original licence SHA-256 `835262a9cbe18af107043fab492b1922dd5ecc8db76f22f95149bc0143ac9847`; gitHead `fe1009f6a225bdb24562f762ecfe03eebc6a01ed`.
- `framer-motion@11.11.17`: archive SHA-256 `ff5917a3de5ebd4bba52e445dcc6ba878c8d7de5a98cdb8367a442271aea484f`, original licence SHA-256 `5ff46083b88563822b0560dd6221ab89d2f74bc97a52d4c97a75020fd62c6f32`; gitHead `fe1009f6a225bdb24562f762ecfe03eebc6a01ed`.

## Self-contained source module identities

All rows below refer to Framer Motion 11.11.17. The original archive member is `package/` plus the listed path. The corresponding motion archive member is `package/dist/es/framer-motion/` plus that path. Hashes are the exact unmodified UTF-8 `sourcesContent` bytes, not claims of byte identity with minified generated spans.

| Original module path | UTF-8 SHA-256 | Mapping points |
|---|---|---|
| `dist/es/utils/array.mjs` | `5881c5c24a76d442d1937a98d43f0db9ccdd459f450401c2f12f4df38763c0e1` | 28 |
| `dist/es/utils/subscription-manager.mjs` | `e9e1e58ff333a1b6d7521c67fe676bb080f1e52f3b1c4e16c5e0a1042d1caedb` | 76 |
| `dist/es/utils/velocity-per-second.mjs` | `3d61e12d7cada0604e45d1a18a62d8ead58642b9247ca5d6e416a33a47f2e6d2` | 11 |
| `dist/es/utils/GlobalConfig.mjs` | `3d8c213c1496971b30a0fce65ebf067e24728606030d84570e1d3914d95732f1` | 3 |
| `dist/es/utils/noop.mjs` | `e9bacd7655a5e25c92bceff22c57687d709d0c556b18cd8103bba49305e8a2e4` | 3 |
| `dist/es/frameloop/batcher.mjs` | `f12d52bbaef27054afefe9cd52347d74058beefde5b7d56985cdb5d982647e7e` | 168 |
| `dist/es/frameloop/frame.mjs` | `d1aadf13af9e394ee407f2b381f36084214adc374963cbc38d9bdc4fcff2207f` | 15 |
| `dist/es/frameloop/render-step.mjs` | `f3112774648f9d20100e409320960e1378d4612a2dc1c5fdbf82e0a438aef1c2` | 108 |
| `dist/es/frameloop/sync-time.mjs` | `075437b4da5785aea375c99436b78c2a38cd467da869af2a70452cf6317978f2` | 31 |
| `dist/es/value/index.mjs` | `b2e296905135b49753dbb5d964ad8000482ff67f000c4829be0e8c76cc8f4bfb` | 378 |
| `dist/es/utils/memo.mjs` | `79b370f1f3e95e2837700cb1abe86e62077e95a0f7ce7d02401a6b6850a54715` | 13 |
| `dist/es/render/dom/scroll/supports.mjs` | `209df6688d583e545cfc91edcbc2f05eb9aac07850a441d6247f1fb0751bfc78` | 7 |
| `dist/es/animation/GroupPlaybackControls.mjs` | `229efa07b71e39da2fc4d332f083e922c5a8647b561627a0202e7a69f9c91597` | 195 |
| `dist/es/utils/time-conversion.mjs` | `77674f15445f20a289730d04ac2d141e67c92b74d48589306ad1978a7229ac43` | 9 |
| `dist/es/animation/generators/utils/velocity.mjs` | `8339ecf4d05059fe31004ba514541c8ac2f99aa433954d7ab5e2a9b9c950526b` | 20 |
| `dist/es/utils/errors.mjs` | `7820153b02dd1485b93a6018e9a19717ba79f7adbf0bf24b4054868c65620501` | 5 |
| `dist/es/utils/clamp.mjs` | `60908b849ba345513d7cbd625b9df1054dbdeaa5cedaa6251b3d1a333495cf54` | 13 |
| `dist/es/animation/generators/spring/find.mjs` | `426ab1691a04e51cb1f0e6bab9e1721e3849e1784358ec2dd04eea0d72c4e0e6` | 204 |
| `dist/es/animation/generators/spring/index.mjs` | `c49bffb3b4b7880345bb20ef7b78ed2f35068cc96598586e97c130fcc60b71b2` | 297 |
| `dist/es/animation/generators/utils/calc-duration.mjs` | `7fc87b273bdcf85759348a14e203ab0b28c10e8d799843ec078141eefda66185` | 31 |
| `dist/es/easing/utils/create-generator-easing.mjs` | `8f1cca38034f4a19e1c4ad94c9d1204093827193cb9525a395a494059c9b780c` | 37 |
| `dist/es/utils/mix/number.mjs` | `ce6b126b03281ba25a6f2fcf4bb5b0035af9cbc09b2976d4b0c791b80546b920` | 10 |
| `dist/es/utils/progress.mjs` | `8bfec2f7ef3751fce30462de4e30f3d614894e75d5061921c6079a24fca8af03` | 17 |
| `dist/es/utils/offsets/fill.mjs` | `230d1004e4ac6017b465951f34c53bfd07d419a621aac6162d11df8c7728fe09` | 32 |
| `dist/es/utils/offsets/default.mjs` | `5cc002587e1f0d564b54f210a436264687d0e07d0aed676802c111b5a5f0640a` | 15 |
| `dist/es/value/utils/is-motion-value.mjs` | `c34668988ddd1c1ad76c5ca6c903b92bc666f37553da0b11fe5be7211c9fe5b2` | 7 |
| `dist/es/render/dom/utils/resolve-element.mjs` | `54b201b08f69417f2b78f45bd2b8451a21e0aed65647ee56952c61572c6f3081` | 53 |
| `dist/es/animation/utils/is-dom-keyframes.mjs` | `f1354fefc4e1577a4c8e3e715756bea74e1e0f03e3b2e1a21d2fac4750d7ee47` | 10 |
| `dist/es/animation/animate/resolve-subjects.mjs` | `36f1251786a1af1f622245a13f8204be0a483d6fbd8938de9b541d5c1a4ca742` | 27 |
| `dist/es/animation/generators/utils/is-generator.mjs` | `4f3a22c6b83f670786c2173f3637a84393dc37a9ceabaa40676005afb26d7f70` | 7 |
| `dist/es/animation/sequence/utils/calc-time.mjs` | `8209dc7564a547bffb6a247ba339d40c8b721d260e99588ed4f89267494554a6` | 37 |
| `dist/es/utils/wrap.mjs` | `97233c21882eefbdf8b577487bf09fb7dd6e8eda0dcb1e25f9fe3e23a08d91b7` | 18 |
| `dist/es/easing/utils/is-easing-array.mjs` | `1965eb2be2eac718b1d0387352e5c077c4fb2276f7fae9e7389a27ece5f9226f` | 8 |
| `dist/es/easing/utils/get-easing-for-segment.mjs` | `2e14cc5e995a8b0b279b4ed213ad4bb7935f3c7f2442f9cff1387d792ba6b70e` | 15 |
| `dist/es/animation/sequence/utils/edit.mjs` | `02e726cc4d4a223af4f56c62f5482ef7ee5eb47ccad059adb6379afa874bbe9a` | 66 |
| `dist/es/animation/sequence/utils/sort.mjs` | `59105069242895b9ebc57ec3e18d89a1815590f4650e09eae1afb4484e39cb11` | 23 |
| `dist/es/animation/sequence/create.mjs` | `91f34e9914eac4596674434f7d70ec0eeba5b1a085fbc9269e11aef8d18daf6f` | 487 |
| `dist/es/render/store.mjs` | `65cfd69451e9c9a28b78a7d5de30974da42416a0aecaff818ff90be9fdd437bd` | 3 |
| `dist/es/render/html/utils/transform.mjs` | `a45327edbe43603e08a302135bf0bde6f1acae84a34fce09a033386579376a42` | 23 |
| `dist/es/animation/utils/default-transitions.mjs` | `3ea136a2b1228819ad20c506a3980d7d87c249b3ca1694161fd7eb344a22260d` | 60 |
| `dist/es/animation/utils/get-value-transition.mjs` | `4dd71ada2bb3c7809530067c761503c8a0bbd8a6f105c90b0a882931098df4d2` | 13 |
| `dist/es/animation/animators/waapi/utils/get-final-keyframe.mjs` | `1dbf8e2f7a513ce748c5f30d1f23be43e95949d7aff0480e871b7bd815588467` | 38 |
| `dist/es/easing/cubic-bezier.mjs` | `291528fc79eb9d93e80a6f6f049ed31a8eb176a7c7926f2eead96f259978f5c7` | 93 |
| `dist/es/easing/modifiers/mirror.mjs` | `3155fa6c428bd465db8d901c772c8655c0de42e6fb99b815d53e831ad1450332` | 16 |
| `dist/es/easing/modifiers/reverse.mjs` | `7216d58d28c2e1b149e3a8c11847f3c566780d1b101f96d2c1eea78cdb90cf54` | 7 |
| `dist/es/easing/back.mjs` | `9d63a8d16c454af413902e1d011ba8ffc00db0230724a669642dee113faf1897` | 12 |
| `dist/es/easing/anticipate.mjs` | `3069d6fdfbfb660fd8cfa1756d978fdd600dabedf2c2f333ab95edd18e2e8a9a` | 16 |
| `dist/es/easing/circ.mjs` | `2a73a87bd97573443d40f3bd326298de14096dbceb165185650eda26e93a7584` | 14 |
| `dist/es/utils/is-zero-value-string.mjs` | `3a23f2bf836e74b2caa81c4c86ea687037ef134469556e239f9e1b9d257327e5` | 5 |
| `dist/es/utils/is-numerical-string.mjs` | `7ca6bd7714b3fb683ef71ef6ef3b8323fdec38df9e285e2cbff701df98f5ce8e` | 6 |
| `dist/es/render/dom/utils/is-css-variable.mjs` | `95e24f516ee7f2544e896228d753fc2e11ddf526ad3627c367d329a5578e8e16` | 27 |
| `dist/es/render/dom/utils/css-variables-conversion.mjs` | `9b08e4fb3dea1bb1817b538dda48b5ec10d202f57d7b9a90ed16468e0b2203b9` | 72 |
| `dist/es/value/types/numbers/index.mjs` | `bc25dfafc1b69b269b85681554e39d08aeb4f794b7a6cdbbdd93f37cb624e8ca` | 26 |
| `dist/es/value/types/numbers/units.mjs` | `3ba3f295f71f6c791ab522e1096b5f099fff6955118741721cc69416eb9b9fec` | 52 |
| `dist/es/render/dom/utils/unit-conversion.mjs` | `3f98220222c84ab10ecf44161a183d233ad8bc24945acd7d56f7fc84725ada78` | 195 |
| `dist/es/render/dom/value-types/test.mjs` | `8d3e88c4dbfd22dcd41f300865b5f3ef99ae05d9227ac196d421c59d33317c94` | 7 |
| `dist/es/render/dom/value-types/dimensions.mjs` | `43dd4d5462ad6f80f954ef2e8e5d2c2ff2e5f171a34039a6dd9d926e4d0e9ef7` | 14 |
| `dist/es/render/dom/value-types/type-auto.mjs` | `7056677f66b0f888c0066ee987151bd85ad819f69c8e8a15e40ddfed3da20301` | 8 |
| `dist/es/render/utils/KeyframesResolver.mjs` | `de958e1c93d8e740f3997d2522670b099c97ce70361ad571b4f009cf38ca3f12` | 321 |
| `dist/es/value/types/utils/sanitize.mjs` | `35f4d3c4d79f265b3c5ba30b6f5e28e4621b5c905a70bf5bc55fb9fd3c733b93` | 8 |
| `dist/es/value/types/utils/float-regex.mjs` | `22c34d4a128371a81c75a3c7883ddc8a91042c923d56be4fe370a38ae41aa305` | 2 |
| `dist/es/value/types/utils/single-color-regex.mjs` | `506e804ee960bfe90a229a2b0e3f3c1afaef62d61eb7aadef79ddfb243bde633` | 3 |
| `dist/es/value/types/color/utils.mjs` | `702d1878b2a5656c15f55b48d504d999297906760567269f0a88f61d8e0052af` | 63 |
| `dist/es/value/types/utils/is-nullish.mjs` | `bf437a195c8af1a2153a18f5f0a950167ee995fa40d3e320e3eedc66e606fcad` | 6 |
| `dist/es/value/types/color/rgba.mjs` | `4331f5fbdff3043f74c0c21945618c2de238bab5796323af2c74e7642be3b6d7` | 52 |
| `dist/es/value/types/color/hex.mjs` | `a051e0572b6f2761b79d52664e9ad9c3ea4f316655baf8d2182530057c03d386` | 94 |
| `dist/es/value/types/color/hsla.mjs` | `36646ce792f368cd1080de558f8e5c4dc9c2fdf343845f08983c987d11714d88` | 39 |
| `dist/es/value/types/color/index.mjs` | `81ea86dfac6e8743fe440d463a060c23a46cdb55aecd54b512522a55e8f1c038` | 44 |
| `dist/es/value/types/utils/color-regex.mjs` | `095346a33305d4e1e019b63d6e3a90bdafea77733ad8592aa784204aefb6ca54` | 2 |
| `dist/es/value/types/complex/index.mjs` | `650950332b32c78eeb514ff0c8b27b375c218a7f04dd7e477d35e9791e0d4984` | 212 |
| `dist/es/value/types/complex/filter.mjs` | `1a88459abb1a982d16dbf0d9759bf77ce001a8db11db99708b7b2f8529dee700` | 81 |
| `dist/es/render/dom/value-types/number-browser.mjs` | `fc70462f8ae06b05e1136c345e47583da408c639b614c7d62e43e87d9d93cd14` | 64 |
| `dist/es/render/dom/value-types/transform.mjs` | `52abbbd924905725adb4aa6db9a5370bb820f2fbae736a59b4675bfdfba6c708` | 49 |
| `dist/es/render/dom/value-types/type-int.mjs` | `6c12aface737eb880e6351384f0b0f2b5e540475a6f1b9e6491c5d3fca43e033` | 6 |
| `dist/es/render/dom/value-types/number.mjs` | `a2e945d0a4aed847deb4de65133c6057855f29a7bf1cf2a1fadbe225d27393fd` | 14 |
| `dist/es/render/dom/value-types/defaults.mjs` | `639df4f7576ed651717c8df054948fe08e8b92cf1c0a5bd6834d961fe801a505` | 29 |
| `dist/es/render/dom/value-types/animatable-none.mjs` | `ffd68f15ef8f18cad9a32210d5d1e2845a00be843dde24de2a005ebf1d25f1c5` | 20 |
| `dist/es/render/html/utils/make-none-animatable.mjs` | `558740b96e97d5738f71df2f1d8cea80ae29e133dbdd1758da81d3893e6c0656` | 53 |
| `dist/es/render/dom/DOMKeyframesResolver.mjs` | `0c7b0ff1c3a8c1bd31334dd204f804dd3e815ff9614cdc2c167fcffd51f5cde6` | 288 |
| `dist/es/animation/utils/is-none.mjs` | `b8f6152821c2296f5363c78641933fb30e3befb6485bb06c756581be0bda72ad` | 14 |
| `dist/es/animation/utils/is-animatable.mjs` | `2e70556481f1e755f9dcb2c53fa226928447c819d291762102760f86439c6c1d` | 22 |
| `dist/es/animation/animators/utils/can-animate.mjs` | `b9112c0f5a7f7c4ca594042e60f969fcf5b1ac2eb186d68e17567d82f052726d` | 74 |
| `dist/es/animation/animators/BaseAnimation.mjs` | `5e0c22f2a5b5c07a28c711d182881bdd609c4124ff33ce84b85669cb0162c24c` | 180 |
| `dist/es/animation/generators/inertia.mjs` | `fc799a1516869fd677a23a12133822b54cb848ef39b59e2a2a0dff3fda20d255` | 189 |
| `dist/es/easing/ease.mjs` | `fd3f203e11085406b5c664165b8a87fcdb81f90820c7e6d3b436ef3b0605fee6` | 19 |
| `dist/es/easing/utils/is-bezier-definition.mjs` | `cfdf00bb621aa2ac461a538590daa188277fbc92f726c023a35ab5f0ab7d94cc` | 8 |
| `dist/es/easing/utils/map.mjs` | `db87a6b130468f08382c624c775c307682eb8baa8d1997de4174d2c161f2d872` | 44 |
| `dist/es/utils/pipe.mjs` | `b3356ea549dc8a47821074b9c916868308e9e33197c8439bfe58caa9d79fa041` | 14 |
| `dist/es/utils/hsla-to-rgba.mjs` | `988e67d3793d7f87b54f962b9d2b9f54f477fbb8808098307a1a3083132a1d33` | 119 |
| `dist/es/utils/mix/immediate.mjs` | `2543ce950d680105341e66199c6ab966031fdaf0891837efd61d17789dd06acb` | 11 |
| `dist/es/utils/mix/color.mjs` | `cb7a12de0bace8e28ffbf5709dff56b503f096126c44d1ace6e74e4afeb3ce00` | 123 |
| `dist/es/utils/mix/visibility.mjs` | `3fd883afbe2284c31bcaf4ece1f4179daa14a9c944957d5fb294a1277b7b5e45` | 24 |
| `dist/es/utils/mix/complex.mjs` | `383602b0fc440c38192e4dcd804efacd12042e34e8a5b5935d06797a4b5542f2` | 252 |
| `dist/es/utils/mix/index.mjs` | `0f1751837d16946f4f41b4ccc5f69fd40089409931cba46b4cbd99b90f66fad8` | 24 |
| `dist/es/utils/interpolate.mjs` | `e34f963459b5f29fd5e8eb68eff7f131f49060ca2e9bc7f7a1090df92da71a13` | 159 |
| `dist/es/animation/generators/keyframes.mjs` | `e5b58d02969cc200908e5498b6cadf9184b1d2565bf013c68bd664cf77bd4bb0` | 82 |
| `dist/es/utils/offsets/time.mjs` | `e335b01f3621d9dadfa9ffc485dba4e5334b8b716d7a659629a824ee880aeb58` | 10 |
| `dist/es/animation/animators/drivers/driver-frameloop.mjs` | `fd302818f1fb54e65f65df00aa3850bfff68883ad1a8cca7d3ff056e07ccc527` | 30 |
| `dist/es/animation/animators/MainThreadAnimation.mjs` | `cc60612530ca65c88de699a9d0060bf9be7f09a26587be9489d5e48b81e27604` | 776 |
| `dist/es/animation/animators/utils/accelerated-values.mjs` | `2df2c380df845accd9d1638db7edbe57e92a76d77a3031b763e79ae60e291c24` | 9 |
| `dist/es/animation/animators/waapi/utils/supports-flags.mjs` | `51272f3e80f76d99d078de42389953f4d70bf4ebbddd79d1f88db8bd165c2eed` | 4 |
| `dist/es/animation/animators/waapi/utils/memo-supports.mjs` | `5cbbe8d9fe0195a379689e91ceef245e1053db2c8002d8184215ca1deb9a8012` | 23 |
| `dist/es/animation/animators/waapi/utils/supports-linear-easing.mjs` | `c685695409450d38ed73dcf783acf664a620f0d6a5d4b6b8268208a2fff83d2b` | 25 |
| `dist/es/animation/animators/waapi/easing.mjs` | `94eefee179279f976fc4db72a016186029f2fffb50bd88e1d453baef751f7592` | 106 |
| `dist/es/animation/animators/waapi/utils/linear.mjs` | `e28102e901ec62219cb5b2fc6c60547d2ccb62b7c0a93a331cf254920586a123` | 39 |
| `dist/es/animation/animators/waapi/index.mjs` | `8c9a0accca538957fa45a9ea85ad4f15c873161d19fa8b485b4a1e526a15dd98` | 68 |
| `dist/es/animation/animators/waapi/utils/attach-timeline.mjs` | `cd49949a1642fff57a400245e481b6a7e5c9417bd3fc8474363c024e77c99a25` | 11 |
| `dist/es/animation/animators/waapi/utils/supports-waapi.mjs` | `4e5ced32236ba723cd7fd327330bcd8d7b2837e552e3b1f5a2c1d1dcb3f34c72` | 10 |
| `dist/es/animation/animators/AcceleratedAnimation.mjs` | `1d8a984d247be274d020d92a1c0df10bb66a6cdabb503e86e862519537ff44e5` | 622 |
| `dist/es/animation/interfaces/motion-value.mjs` | `a7c7e0d9270f540f36326dd17fa308f532c974bbd10690691ea9416ae10ade5f` | 167 |
| `dist/es/animation/utils/is-transition-defined.mjs` | `5f28814f090f8e66f3e66f314c90b57ecba3b3bbfe670f3f238602f5b0fc04ea` | 28 |
| `dist/es/utils/resolve-value.mjs` | `1312739e71e3703ee40f1aa8406d62f04eed3a8a9c30a9723fb7f73f696271fe` | 10 |
| `dist/es/animation/utils/is-keyframes-target.mjs` | `d63955b80604465d8fd23d6df880fbb3c2b71af3bf22e455f1832e231e15503f` | 5 |
| `dist/es/render/utils/resolve-variants.mjs` | `9ee35a0e7fabd7aaa807f0986bb460dc134c74dd7e0c7138e29d0fd71ba0fd51` | 84 |
| `dist/es/render/utils/setters.mjs` | `41c60c058c004007ae7bd87f126f456d025ed5521e1331702144045ba89255e8` | 55 |
| `dist/es/render/utils/resolve-dynamic-variants.mjs` | `07faa3ef68a08e7d49a42277c8e04fd3c6a8ace25d30ff10b186e401d53bd4d9` | 19 |
| `dist/es/render/dom/utils/camel-to-dash.mjs` | `9caecbc0585ed900e886fe7cf4984cade34668c05a871590157ab8c30792dec4` | 8 |
| `dist/es/animation/optimized-appear/data-id.mjs` | `de26c0f19be4c883fc2e8cb97d476e7d6903415bb0bae01a655f8fc68da7aa63` | 4 |
| `dist/es/animation/optimized-appear/get-appear-id.mjs` | `3f9fec4368d045c0c799b37ed7567cf0aa948218e08dc4fb622fd784602cfcb6` | 8 |
| `dist/es/value/use-will-change/add-will-change.mjs` | `6946b7670a4a7915ce221331fb3d1b91bd268a76cb9e9d62bf2691bdf2c8a1a2` | 16 |
| `dist/es/value/use-will-change/is.mjs` | `96b986a105d1086132675b244f76ab1477166e15a43aeadff5e66aec5aeaf7ea` | 8 |
| `dist/es/animation/interfaces/visual-element-target.mjs` | `230028c523118ba302d6a8819c6a06f1efcdc975c12f15db56429e3dfd3755d6` | 173 |
| `dist/es/projection/styles/scale-correction.mjs` | `b93eab8a4f33fd9686d9a4b480180f9c037a6d325adf14fd56eb0cede2cd8a9b` | 3 |
| `dist/es/motion/utils/is-forced-motion-value.mjs` | `fd2d4cc55c80a647630dcd9a436b3ff26f868099bbee7fd685826bcfd8d47ff0` | 22 |
| `dist/es/render/html/utils/scrape-motion-values.mjs` | `0c6acc5e9c3f77584c78133233cbc2d2bfa69adc6d7f73820b578dd72db09e8f` | 49 |
| `dist/es/utils/is-browser.mjs` | `637b50f21edeb0d779b261ea45ac153b1a98992d5f6b735b654d9c9ce52a61c1` | 4 |
| `dist/es/utils/reduced-motion/state.mjs` | `1c237a0396328d5baf822e181a77d5ac018d8a5cfb62569e5b27a42a6e6e25ff` | 8 |
| `dist/es/render/utils/variant-props.mjs` | `c69a2ba49f0aff9b3ca893bef7c66c60366339d6ba0ba8b68d80bb07f4ffe215` | 11 |
| `dist/es/render/utils/is-controlling-variants.mjs` | `8820d7746d35493a24600b30c6b970e53796c74528a8696182e0f5c3192a8e2a` | 22 |
| `dist/es/animation/utils/is-animation-controls.mjs` | `ebc7045a0e77beaebd22f17879218d2a7248258b90297b7ca475875d171c2fb6` | 9 |
| `dist/es/render/utils/is-variant-label.mjs` | `c8753da108a97e48e42087f802b23b4a844ee1eb4333439449bc235a363f00c7` | 9 |
| `dist/es/motion/features/definitions.mjs` | `9f0530a2b83c9bbc7f833ef1ac41860b0d192a2f0fbec905f9e9d0caa75e13cf` | 66 |
| `dist/es/render/dom/value-types/find.mjs` | `c63957b8a4d28f431967a51cb811971c05f6f75d7348641d003f47590b1bc578` | 13 |
| `dist/es/projection/geometry/models.mjs` | `325e968e4ec625e6de241c9d223fce9dc0434318600584e6a6be500823977fcb` | 40 |
| `dist/es/render/VisualElement.mjs` | `7b35d30a31eb1bbe2c57d554f86a8037bfe9910e56216fcd1ed412f02c795840` | 981 |
| `dist/es/utils/reduced-motion/index.mjs` | `eab33bb362552f4d1869ca9cfbdaf34142557bb0a5a103e6f22610627f618dfe` | 30 |
| `dist/es/render/utils/motion-values.mjs` | `9900e850a91f6ca2be15df99b64649870c41610011ad919e1ec6a2bc22dcc588` | 91 |
| `dist/es/render/dom/DOMVisualElement.mjs` | `4b0ec67995e85b8608e6f6911768bcbc47371963219b5d8700a259c73c629bf0` | 47 |
| `dist/es/render/dom/value-types/get-as-type.mjs` | `6fec2c940b7db49520aa5cbfe14b9f51b6e923850d9efdc5b5c14add9083939c` | 12 |
| `dist/es/render/html/utils/build-transform.mjs` | `0598e9748f6009738cea084ef32aad30d14d30edc8ce791edda7abe4a785e030` | 97 |
| `dist/es/render/html/utils/build-styles.mjs` | `40d80cc143e8e42521cef40a982be6dea28e4cac9d396e5d407ee80ac618b4f0` | 97 |
| `dist/es/render/svg/utils/transform-origin.mjs` | `5978fb0059c97c81f132197041b6e9563e1107689d562daeddd2b8c8019715af` | 34 |
| `dist/es/render/svg/utils/path.mjs` | `282512d8356944034f589e6fa2610a29bced54485b13b1cdad50d77b95443dae` | 52 |
| `dist/es/render/svg/utils/build-attrs.mjs` | `a0cdb624a5fcacf83a05ddf6fcb5eaf39873cd8d3619d179c2c9b721c4535c4a` | 107 |
| `dist/es/render/svg/utils/camel-case-attrs.mjs` | `233cc1aba8c577cd1c08e0c531f8fba0f95549e8b570a258b302e9d46003139b` | 28 |
| `dist/es/render/html/utils/render.mjs` | `f97bc11a8b6112781db035fb8ec23637f750088ca871b7218f5a219c96642f7f` | 29 |
| `dist/es/render/svg/SVGVisualElement.mjs` | `97a255d684b44436899ad16cf1e1b7926be112c76edb8378df1ed7e5fbc1dd16` | 103 |
| `dist/es/render/svg/utils/scrape-motion-values.mjs` | `85c9163ed2a2d962c36cf5a5b2b384de7ed6d816ea37adeaa994b97cc6770997` | 39 |
| `dist/es/render/svg/utils/render.mjs` | `3dae7de5f0bb34cb58c503083ac018543a1014dee4addf9173a40844b224962b` | 27 |
| `dist/es/render/svg/utils/is-svg-tag.mjs` | `50191756d05dd771a547294012592b578b7b30d8ec0d6458e62ebd7b81958879` | 7 |
| `dist/es/render/html/HTMLVisualElement.mjs` | `eaa1ad8f896bebcc271bdec17c481796cd90c9e97b712320bed6376e7e2c854f` | 122 |
| `dist/es/projection/utils/measure.mjs` | `7f232f4fe3455d861d0d780d708ef3bc024a66c72003bdaa3dd0758636384469` | 10 |
| `dist/es/projection/geometry/conversion.mjs` | `5b2cf7f08ac4ab956fc89e7e713d1b979962e9d3f0fe6020c03c8412bc93e6af` | 65 |
| `dist/es/render/object/ObjectVisualElement.mjs` | `74f69aae1b4a623f4dd14b994baac66f8a6a9f92bd77a5f6f4535e2cf87be5f9` | 80 |
| `dist/es/animation/utils/create-visual-element.mjs` | `d80dc3e329f1b628045f97289c167fb122a06b27d789a68b2281c1702a6f985f` | 71 |
| `dist/es/render/dom/utils/is-svg-element.mjs` | `585657d09624c93ee3ea96782fa4d0fd5e4cdc82e8039ce38b8ee1aeec3ac49f` | 9 |
| `dist/es/animation/animate/subject.mjs` | `b5c8f979056b5fdba6311466a1a83106215c939b081ae9db517f4b3feea8fedc` | 103 |
| `dist/es/animation/animate/single-value.mjs` | `32b52ca75ea3240086341e309060f6dba5d70f3a9771656fe260e920c9371ceb` | 22 |
| `dist/es/animation/animate/sequence.mjs` | `3b2084af2dc41e41ab3db542fc8163fddf5735d067617296c033b05fa86cffd7` | 31 |
| `dist/es/animation/animate/index.mjs` | `45146cd183e999b2abb336f6c39657376a718400c68db126b0d3a476ac6f5fe0` | 48 |
| `dist/es/animation/animators/waapi/utils/style.mjs` | `22b1f6a60e914991ce0f38bd70abbac237814f11a173220568a77ac74a5fdf12` | 22 |
| `dist/es/animation/animators/waapi/utils/supports-partial-keyframes.mjs` | `4a8d4a71493907b7d8b628a3575a3e77223702d2e238f7ef1246a55c97c2eb06` | 22 |
| `dist/es/animation/animators/waapi/NativeAnimation.mjs` | `fccf3bb4781532adb7877b7f7f0af5c6b6b9ee2c5c4c61d32c929e2e403d1018` | 423 |
| `dist/es/animation/animators/waapi/animate-style.mjs` | `ffe7e4e94b5ab63595886336c0eb7b961e90e02d02112dd42331a6cef0a39713` | 18 |
| `dist/es/animation/animators/waapi/animate-elements.mjs` | `53bceb036cb5df4d6420dd4d64d75898c27050334da379854309797f7713fd4a` | 81 |
| `dist/es/render/dom/resize/handle-element.mjs` | `8277742ec6cda4d98b040169002f5da8ca340ba50a08721e141aa331ee84a933` | 145 |
| `dist/es/render/dom/resize/handle-window.mjs` | `091ddb90b748781445e6e75813a3e09dc6e993631db5e58bf00632723ffa171f` | 53 |
| `dist/es/render/dom/scroll/info.mjs` | `cc7e48abf29b1b6c4fafbefccadc1ea1dc6e71ce44b2fac9ae66d3e5c4c6646c` | 143 |
| `dist/es/render/dom/scroll/offsets/presets.mjs` | `f3c6629ea4cb8665d8618037d414af6ede9028acd5489437ab29bd9ecaf9e692` | 35 |
| `dist/es/render/dom/scroll/offsets/edge.mjs` | `3edee73420f9fd50a19a53ce0e77d5763505f9caf211cf93b677ea3333fb42c8` | 71 |
| `dist/es/render/dom/scroll/offsets/offset.mjs` | `12977658f73518f01dfe54268f00be382c9750755390067715101d8d3ced7a47` | 60 |
| `dist/es/render/dom/scroll/offsets/index.mjs` | `4df40abef43c3885c3e0e80d8c201966b2436ad6e6d580ebd8fa3152ca4f7224` | 149 |
| `dist/es/render/dom/scroll/offsets/inset.mjs` | `568eb80aa32ac9a9522e70fc88f7367a628b67ab4219a5e3a0a8cb9abb065185` | 101 |
| `dist/es/render/dom/scroll/on-scroll-handler.mjs` | `3ed8d06d4ede1f6b5cbe7984473ad1d84688d066f12f60d85cba5b80292c0a9f` | 103 |
| `dist/es/render/dom/scroll/track.mjs` | `10c86563baf07969ae4862a0c35c3155fbef0107ce501d8cc427e8a65b7bc045` | 191 |
| `dist/es/render/dom/resize/index.mjs` | `c7d412637142ad3e17665fdf7b102f03fb124901814da236bf9eafc1358f199a` | 11 |
| `dist/es/render/dom/scroll/observe.mjs` | `1f2b021c09ddf01e9ad08b5877ecd62c5c3fba6f839a6e2f61543de4a886dff0` | 36 |
| `dist/es/render/dom/scroll/index.mjs` | `e0c8677a67e95b7677be2a9b2e5a03eb96346c2c14d68f7949352fba765b394f` | 197 |
| `dist/es/render/dom/viewport/index.mjs` | `a8e246ed4b33ec8adf961e7741e9b53e50710f918d5c965210970d1f6bd243ca` | 93 |
| `dist/es/easing/steps.mjs` | `4c94181c8932269c9cbe965582c1da98d7ab20bf20e52e84b5b3def8626d9185` | 38 |
| `dist/es/animation/utils/stagger.mjs` | `2ecd97de4c43050ed3fb80e25f1de79e0a9bb0ca126c7da3a383cfce3963e041` | 75 |
| `dist/es/utils/transform.mjs` | `a4dbf6fe0392f9d62ac0f6f858d81038e340c44a3f6e53ffc0ae2d3a6513c228` | 59 |
| `dist/es/utils/delay.mjs` | `87bd0a19379efdb11e7e7d6601a6086bcc9221f17b349629a084107a3f6fa799` | 41 |
| `dist/es/utils/distance.mjs` | `96ed69b953dbaa475311c303b432460125e7d1c5634f688aba0ade0dc01268c2` | 34 |
| `dist/es/frameloop/index-legacy.mjs` | `1aec225b6469943d3c67ef013dbe4d3c12ca337a148c05200ea9fe5d7a2e0ead` | 16 |

## Record contribution

Copyright (c) 2026 PAISHU applies only to the newly authored explanatory attribution record. That record text is licensed under the MIT permission and disclaimer terms reproduced in the adjacent `motion.LICENSE.md`; this does not change the independent Framer copyright, extend the upstream licence to other local additions, or certify historical authorship.

<!-- PAISHU_META created_at=2026-10-05T13:34:12.508138+00:00 updated_at=2026-10-05T13:34:12.508211+00:00 last_verified_at=2026-10-05T13:34:12.508213+00:00 authority_scope=component-provenance source_hash=45615c1e7639fb9828942d0689c897e745690b0f6df13022223c9409fc01557c freshness_status=current supersedes=none -->

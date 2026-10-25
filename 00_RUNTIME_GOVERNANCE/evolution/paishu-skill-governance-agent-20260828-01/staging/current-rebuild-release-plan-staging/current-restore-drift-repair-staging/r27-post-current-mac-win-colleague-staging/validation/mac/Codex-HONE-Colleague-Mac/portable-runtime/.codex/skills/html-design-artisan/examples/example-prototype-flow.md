# Example - 🖱️ Interactive Prototype 全流程示例

> 端到端范例:从用户请求到交付可点击 Tweakable 原型的完整流程。

---

## 场景

**用户消息**:
> 帮我做一个食品外卖 app 的 onboarding 流程原型,iOS,4 屏左右,想要暖色调,能切换几种风格看看。

---

## Step 1:ASK 阶段

```
好,食品外卖 onboarding。几个关键问题:

1. 产品定位
   - 面向谁?(学生 / 上班族 / 家庭用户 / 老年人)
   - 品类偏哪个?(快餐 / 健康餐 / 家常菜 / 国际菜)
   - 是跑腿模式还是平台入驻?

2. onboarding 目标
   - 4 屏里我们要用户做什么?(授权定位 / 选品类偏好 / 注册 / 首单引导?)
   - 有没有价值主张要强调?

3. 设计上下文
   - 有 logo / 品牌色吗?
   - 参考的竞品 / 喜欢的 app?
   - 是否有现成 UI kit?

4. "暖色调" 具体是?
   - 焦糖 / 番茄红 / 橙 / 金黄 / 赤陶 / 米色 + accent?
   - 有色卡参考?

5. "几种风格" 具体探索什么?
   - 视觉风格变体(brutalist / editorial / friendly)?
   - 信息密度变体(紧凑 / 宽松)?
   - 交互节奏变体(快速 skip / 详细引导)?

6. 输出
   - 最终是只要原型还是要用 Tweaks 实时切换?
```

**用户回复**(假设):
- 面向 25-35 岁都市上班族,主打 30 分钟快速健康午餐
- onboarding 目标:定位授权 → 偏好选择 → 注册 → 首单 20 元券
- 没 logo / 无 UI kit,参考 Olo / Caviar 那种有质感感觉
- 暖色偏焦糖 + 米色 + 少量绿(健康)
- 视觉风格变体:2 个(editorial 精致 vs friendly 亲切)
- 要 Tweaks 实时切换风格,方便给合伙人看

---

## Step 2:EXPLORE 阶段

没 UI kit → 本任务 = **E02 + E05 + E07**(原型 + Tweaks + 前端美学)

### 视觉 DNA 决策

**方向 A(Editorial - 精致)**:
- 字体:`Fraunces`(variable serif,显质感)+ `Inter`(body)
- 色彩:#FAF3E0(米色背景)/ #3A2B1F(深焦糖)/ #D97848(焦糖 accent)/ #5B7553(森林绿)
- 间距宽松,大标题
- 图片 full-bleed 食物摄影

**方向 B(Friendly - 亲切)**:
- 字体:`Bricolage Grotesque`(圆润)+ `Inter`(body)  
- 色彩:同上的暖调基础,但 accent 更亮(#E8944A + #6A9B5A)
- 间距紧凑,圆角大(16-20px)
- Icon 多一些,氛围轻松

### 屏幕流规划

```
Screen 1: Welcome + Location permission
Screen 2: Preferences(图片选偏好)
Screen 3: Account creation(手机号 + OTP)
Screen 4: First order coupon + CTA
```

---

## Step 3:PLAN 阶段

```html
<!--
=== Lunch Delivery Onboarding Prototype · 设计决策 ===

产品:30min 快速健康午餐 app,目标都市白领
流程:Welcome → Preferences → Signup → Coupon(4 屏)
方向:两个变体用 Tweaks 实时切换 - Editorial 精致 vs Friendly 亲切

视觉系统:
  - 共享:暖色基调(米色 / 焦糖 / 森林绿)
  - Editorial:Fraunces serif, 宽松, 摄影,质感
  - Friendly:Bricolage, 紧凑, icon,轻松

Tweaks 暴露:
  - 主视觉变体(A/B)
  - 字号(可读性测试)
  - 主色温(更暖 vs 更冷)

iOS 框架:用 ios_frame.jsx starter(状态栏 + safe area 自动)

-->
```

---

## Step 4:BUILD 阶段

### 4.1 文件结构(拆分)

```
Lunch App Onboarding.html         (根,< 100 行)
├── components.jsx                 (Button / Chip / Heading 等)
├── screens.jsx                    (Welcome / Preferences / Signup / Coupon)
├── tweaks.jsx                     (TweaksPanel)
└── tokens.jsx                     (主题 token, 两套)
```

### 4.2 tokens.jsx 核心

```jsx
const EDITORIAL_TOKENS = {
  fontHeading: "'Fraunces', serif",
  fontBody: "'Inter', sans-serif",
  radiusMd: "8px",
  spacingScale: [4, 8, 16, 24, 48],
  headingWeight: 400,  /* Fraunces 足够有质感 */
};

const FRIENDLY_TOKENS = {
  fontHeading: "'Bricolage Grotesque', sans-serif",
  fontBody: "'Inter', sans-serif",
  radiusMd: "20px",
  spacingScale: [4, 6, 12, 20, 40],
  headingWeight: 600,
};

Object.assign(window, { EDITORIAL_TOKENS, FRIENDLY_TOKENS });
```

### 4.3 Tweaks 默认值(在根 HTML 里,inline script)

```html
<script type="text/babel">
  const TWEAK_DEFAULTS = /*EDITMODE-BEGIN*/{
    "variant": "editorial",
    "primaryColor": "#D97848",
    "bodyFontSize": 16,
    "warmth": 50
  }/*EDITMODE-END*/;
</script>
```

### 4.4 App 组件骨架

```jsx
// main inline script
const { useState, useEffect } = React;

let setTweaksVisible = null;

window.addEventListener('message', (e) => {
  if (e.data?.type === '__activate_edit_mode' && setTweaksVisible) setTweaksVisible(true);
  if (e.data?.type === '__deactivate_edit_mode' && setTweaksVisible) setTweaksVisible(false);
});

function App() {
  const [tweaks, setTweaks] = useState(TWEAK_DEFAULTS);
  const [visible, setVisible] = useState(false);
  const [currentScreen, setScreen] = useState(0);
  
  useEffect(() => { setTweaksVisible = setVisible; }, []);
  useEffect(() => {
    window.parent.postMessage({ type: '__edit_mode_available' }, '*');
  }, []);
  
  const updateTweak = (key, value) => {
    setTweaks(prev => ({ ...prev, [key]: value }));
    window.parent.postMessage({
      type: '__edit_mode_set_keys',
      edits: { [key]: value }
    }, '*');
  };
  
  const tokens = tweaks.variant === 'editorial' ? EDITORIAL_TOKENS : FRIENDLY_TOKENS;
  
  const screens = [WelcomeScreen, PreferencesScreen, SignupScreen, CouponScreen];
  const ScreenComponent = screens[currentScreen];
  
  return (
    <>
      <IOSFrame>
        <ScreenComponent 
          tokens={tokens} 
          tweaks={tweaks}
          onNext={() => setScreen(s => Math.min(s + 1, 3))}
          onBack={() => setScreen(s => Math.max(s - 1, 0))}
        />
      </IOSFrame>
      
      {visible && <TweaksPanel tweaks={tweaks} onUpdate={updateTweak} />}
    </>
  );
}

ReactDOM.createRoot(document.getElementById('root')).render(<App />);
```

### 4.5 Screen 1:Welcome

```jsx
// screens.jsx
const WelcomeScreen = ({ tokens, tweaks, onNext }) => (
  <div style={{
    background: '#FAF3E0',
    color: '#3A2B1F',
    width: '100%',
    height: '100%',
    padding: 24,
    fontFamily: tokens.fontBody,
    fontSize: tweaks.bodyFontSize,
    display: 'flex',
    flexDirection: 'column',
    justifyContent: 'space-between'
  }}>
    <div style={{ paddingTop: 80 }}>
      <div style={{ 
        width: 64, height: 64, 
        background: tweaks.primaryColor, 
        borderRadius: tokens.radiusMd 
      }} />
      <h1 style={{
        fontFamily: tokens.fontHeading,
        fontSize: tokens.fontHeading.includes('Fraunces') ? 48 : 40,
        fontWeight: tokens.headingWeight,
        lineHeight: 1.1,
        marginTop: 24
      }}>
        30 分钟<br/>送到你桌前的<br/>健康午餐
      </h1>
      <p style={{ marginTop: 16, color: '#6B5744' }}>
        授权位置,我们来找 5km 内最快的厨房
      </p>
    </div>
    
    <button 
      onClick={onNext}
      style={{
        height: 56,
        background: tweaks.primaryColor,
        color: 'white',
        border: 'none',
        borderRadius: tokens.radiusMd,
        fontSize: 17,
        fontWeight: 600,
        fontFamily: tokens.fontBody,
        cursor: 'pointer'
      }}
    >
      允许位置权限
    </button>
  </div>
);

// 其它 3 屏略...

Object.assign(window, { WelcomeScreen, PreferencesScreen, SignupScreen, CouponScreen });
```

### 4.6 TweaksPanel

```jsx
// tweaks.jsx
const TweaksPanel = ({ tweaks, onUpdate }) => (
  <div style={{
    position: 'fixed', bottom: 16, right: 16,
    background: 'white', padding: 16, borderRadius: 12,
    boxShadow: '0 8px 32px rgba(0,0,0,0.12)',
    zIndex: 9999, minWidth: 240, fontSize: 13
  }}>
    <div style={{ fontWeight: 600, marginBottom: 12 }}>Tweaks</div>
    
    <div style={{ marginBottom: 12 }}>
      <div style={{ marginBottom: 4 }}>Variant</div>
      <select value={tweaks.variant}
              onChange={e => onUpdate('variant', e.target.value)}
              style={{ width: '100%', padding: 4 }}>
        <option value="editorial">Editorial (精致)</option>
        <option value="friendly">Friendly (亲切)</option>
      </select>
    </div>
    
    <div style={{ marginBottom: 12 }}>
      <div style={{ marginBottom: 4 }}>Primary Color</div>
      <input type="color" value={tweaks.primaryColor}
             onChange={e => onUpdate('primaryColor', e.target.value)}
             style={{ width: '100%', height: 32 }} />
    </div>
    
    <div>
      <div style={{ marginBottom: 4 }}>Body Font Size: {tweaks.bodyFontSize}px</div>
      <input type="range" min="14" max="20" value={tweaks.bodyFontSize}
             onChange={e => onUpdate('bodyFontSize', +e.target.value)}
             style={{ width: '100%' }} />
    </div>
  </div>
);

Object.assign(window, { TweaksPanel });
```

---

## Step 5:VERIFY 阶段

### 5.1 `done("Lunch App Onboarding.html")`
- 检查 console clean
- 确认 iOS frame 正确显示
- 确认 Tweaks toggle 能打开面板

### 5.2 手动测试流程
- 点 "允许位置权限" → Screen 2
- Screen 2 → 3 → 4
- 切换 variant → 视觉确实变了
- 改 primary color → 按钮色变了
- 调字号 → 正文字号变了

### 5.3 `fork_verifier_agent()`
后台深度检查。

### 5.4 简短收尾

```
Lunch App Onboarding 原型已交付(4 屏 + 两个风格变体)。

Caveats:
· 食物摄影占位已留(Screen 4 coupon 那里),替换真图后立刻有质感提升
· Screen 2 的 preference chips 用的是文字,加 emoji 或 icon 效果更饱满
· 两个 variant 是刻意对比,上线时建议选一个做到完整度

Next steps:
· 跑一两轮 5-second test,看哪个 variant 合伙人更有反应
· 确定方向后,补齐 error states / loading states
· Pick 后进 high-fi 设计(真食物摄影 + 精细动效)
```

---

## 关键教训

1. **模糊需求("几种风格")必须追问**——视觉 / 信息密度 / 交互节奏,差别很大
2. **iOS 原型用 ios_frame starter**——不要手画 notch
3. **Tweaks 默认暴露 2-3 个有意思的参数**——不多不少
4. **多文件 JSX 拆分,每个 < 1000 行**
5. **文件末尾 `Object.assign(window, {...})`**——跨文件共享必须
6. **variant 对比给合伙人看,不是给最终用户**——早期探索期的合理用法

---

**版本**:v1.0 | **作者**:<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.

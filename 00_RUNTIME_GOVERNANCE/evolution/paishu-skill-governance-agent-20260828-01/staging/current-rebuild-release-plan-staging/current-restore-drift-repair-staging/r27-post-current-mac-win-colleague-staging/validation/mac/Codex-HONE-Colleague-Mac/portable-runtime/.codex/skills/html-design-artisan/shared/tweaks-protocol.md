# Shared - 🎛️ Tweaks 协议 · 双向通信规范

> E05 引擎的详细实施手册。任何需要"用户实时调节设计参数"的产物都必须遵守此协议。

---

## 一、协议概览

Tweaks 是托管平台(如 Claude Artifacts)与 artifact iframe 之间的**双向 postMessage 通信**,允许:
- 用户点击 toolbar Tweaks 按钮 → 平台通知 artifact 显示 tweak 面板
- 用户调整参数 → artifact 通知平台持久化到源文件

---

## 二、消息类型清单

### 2.1 接收的消息(artifact listener)

| 消息 | 来源 | 动作 |
|------|------|------|
| `{type: '__activate_edit_mode'}` | 平台 → artifact | 显示 Tweaks 面板 |
| `{type: '__deactivate_edit_mode'}` | 平台 → artifact | 隐藏 Tweaks 面板 |

### 2.2 发送的消息(artifact → 平台)

| 消息 | 动作 |
|------|------|
| `{type: '__edit_mode_available'}` | 宣告"我支持 Tweaks",让平台 toolbar 显示 toggle |
| `{type: '__edit_mode_set_keys', edits: {...}}` | 通知平台持久化某些参数值 |

---

## 三、实现代码骨架

```html
<!DOCTYPE html>
<html>
<head>
  <script type="text/babel">
    // ===== Step 1: 注册 listener(必须在所有其它逻辑前)=====
    let setTweaksVisible = null;
    
    window.addEventListener('message', (e) => {
      if (!e.data || typeof e.data !== 'object') return;
      if (e.data.type === '__activate_edit_mode' && setTweaksVisible) {
        setTweaksVisible(true);
      }
      if (e.data.type === '__deactivate_edit_mode' && setTweaksVisible) {
        setTweaksVisible(false);
      }
    });
    
    // ===== Step 2: 定义默认值块(必须是合法 JSON,必须唯一,必须在 inline script)=====
    const TWEAK_DEFAULTS = /*EDITMODE-BEGIN*/{
      "primaryColor": "#D97757",
      "fontSize": 16,
      "headingScale": 1.25,
      "density": "comfortable",
      "variant": "card-first",
      "darkMode": false
    }/*EDITMODE-END*/;
    
    // ===== Step 3: React 组件使用默认值 + 状态 =====
    const { useState, useEffect } = React;
    
    function App() {
      const [tweaks, setTweaks] = useState(TWEAK_DEFAULTS);
      const [tweaksVisible, setVisible] = useState(false);
      
      // 暴露 setter 给 message listener
      useEffect(() => { setTweaksVisible = setVisible; }, []);
      
      // ===== Step 4: 宣告 available(必须在 listener 注册后)=====
      useEffect(() => {
        window.parent.postMessage({ type: '__edit_mode_available' }, '*');
      }, []);
      
      // ===== Step 5: 更新参数时,本地应用 + 通知平台持久化 =====
      const updateTweak = (key, value) => {
        setTweaks(prev => ({ ...prev, [key]: value }));
        window.parent.postMessage({
          type: '__edit_mode_set_keys',
          edits: { [key]: value }
        }, '*');
      };
      
      return (
        <div>
          {/* 主设计内容,使用 tweaks 状态 */}
          <MainDesign tweaks={tweaks} />
          
          {/* Tweaks 面板(仅 visible 时渲染)*/}
          {tweaksVisible && (
            <TweaksPanel tweaks={tweaks} onUpdate={updateTweak} />
          )}
        </div>
      );
    }
    
    // ===== Step 6: Tweaks 面板 UI =====
    function TweaksPanel({ tweaks, onUpdate }) {
      return (
        <div style={{
          position: 'fixed', bottom: 16, right: 16,
          background: 'white', padding: 16, borderRadius: 12,
          boxShadow: '0 8px 32px rgba(0,0,0,0.12)',
          zIndex: 9999, minWidth: 280
        }}>
          <h3 style={{ margin: '0 0 12px', fontSize: 14 }}>Tweaks</h3>
          
          <label>Primary Color
            <input type="color" value={tweaks.primaryColor}
                   onChange={e => onUpdate('primaryColor', e.target.value)} />
          </label>
          
          <label>Font Size: {tweaks.fontSize}px
            <input type="range" min="12" max="24" value={tweaks.fontSize}
                   onChange={e => onUpdate('fontSize', +e.target.value)} />
          </label>
          
          <label>Variant
            <select value={tweaks.variant}
                    onChange={e => onUpdate('variant', e.target.value)}>
              <option value="card-first">Card-First</option>
              <option value="list-first">List-First</option>
              <option value="editorial">Editorial</option>
            </select>
          </label>
          
          <label>
            <input type="checkbox" checked={tweaks.darkMode}
                   onChange={e => onUpdate('darkMode', e.target.checked)} />
            Dark Mode
          </label>
        </div>
      );
    }
    
    ReactDOM.createRoot(document.getElementById('root')).render(<App />);
  </script>
</head>
<body>
  <div id="root"></div>
</body>
</html>
```

---

## 四、关键约束总结

### 4.1 执行顺序(Timing Critical)
1. 注册 `message` listener
2. 然后才 post `__edit_mode_available`

**错序 = 静默失败**:如果先 post available,平台可能在 listener 还没挂上时就发 activate,消息被丢弃,tweaks 永远不出现。

### 4.2 EDITMODE 块约束
- **有且只有一个** `/*EDITMODE-BEGIN*/{ ... }/*EDITMODE-END*/` 块(起始标记是 `/*EDITMODE-BEGIN*/`,结束标记是 `/*EDITMODE-END*/`,花括号 `{...}` 在两个标记之间包住合法 JSON)
- **必须在 root HTML 文件的 inline `<script>` 里**,不能在外部 src 引入的文件里
- **必须是合法 JSON**:
  - 所有 key 用双引号
  - 所有字符串值用双引号
  - 不能有注释
  - 不能有尾逗号

### 4.3 只 post 变化的 key
```jsx
// ✅ 好 —— 只 post 改变的一项
onUpdate('fontSize', 18);
// → post: { edits: { fontSize: 18 } }

// ❌ 差 —— 不要全量 post
window.parent.postMessage({
  type: '__edit_mode_set_keys',
  edits: { ...allTweaks }  // 不必要,平台会 merge
}, '*');
```

平台做 merge,只发变化的 key 更高效更清晰。

### 4.4 本地状态必须先更新,再 post
```jsx
// ✅ 双轨:本地立即应用 + 平台异步持久化
setTweaks(prev => ({ ...prev, [key]: value }));
window.parent.postMessage({...}, '*');
```

如果只 post 不 setState,用户拨动滑块 UI 不动 = 崩溃体验。

---

## 五、面板设计规范

### 5.1 位置
- 浮动右下角 (`position: fixed; bottom: 16px; right: 16px`)
- 或右侧 drawer(复杂场景)
- **不遮挡主设计**

### 5.2 控件类型速配

| 参数类型 | 推荐控件 |
|---------|---------|
| 色彩 | `<input type="color">` 或色板 palette |
| 数值(有范围) | `<input type="range">` + 数值显示 |
| 数值(无范围) | `<input type="number">` |
| 枚举(少) | `<select>` 或 radio |
| 枚举(多) | dropdown + search |
| 布尔 | `<input type="checkbox">` 或 switch |
| 字体 | `<select>` with font-family preview |

### 5.3 标题
- 面板顶部写 **"Tweaks"**(与 toolbar toggle 同名)

### 5.4 关闭状态
- `tweaksVisible === false` 时面板完全消失
- 不是变暗 / 缩小 —— 是不渲染

---

## 六、默认暴露什么参数

用户没说要 Tweaks 时,**默认暴露 1-2 个有意思的参数**:
- 主色(最"情感"维度)
- 字号(可读性)
- variant 切换(如果有)

### 克制清单
- 暴露 > 8 个参数 = 认知过载
- 暴露无语义参数 = 噪音
- 让用户觉得"我调了半天不知道在调什么" = 失败

---

## 七、跨 iframe 的兼容性

### 7.1 托管环境
- `window.parent !== window` → post 生效
- 平台接收 `__edit_mode_available` 后显示 toggle

### 7.2 本地打开(非托管)
- `window.parent === window` → post 成空转(无害)
- Tweaks 面板仍能本地展开(如果你提供了 toggle button)

### 7.3 Bootstrap 式本地 toggle
```jsx
// 在开发/本地环境,给个手动 toggle
useEffect(() => {
  if (window.parent === window) {
    // 本地环境,默认展开 Tweaks
    setVisible(true);
  }
}, []);
```

---

## 八、反模式清单

- ❌ 先 post `__edit_mode_available`,后注册 listener
- ❌ EDITMODE 块里写 JS 字面量(单引号、尾逗号、注释)
- ❌ 定义多个 EDITMODE 块
- ❌ 把 EDITMODE 块放在外部 `src` 文件里
- ❌ 只 post 不 setState(UI 不动)
- ❌ 只 setState 不 post(刷新丢失)
- ❌ 在 Tweaks off 时仍渲染面板
- ❌ 暴露 > 10 个参数
- ❌ 参数命名用 kebab-case(`font-size` ❌, `fontSize` ✅)

---

**版本**:v1.0 | **作者**:<UserName> DESIGN | Copyright © 2026 by <UserName>. All rights reserved.

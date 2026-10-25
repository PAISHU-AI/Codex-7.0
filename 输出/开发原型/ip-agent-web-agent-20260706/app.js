const skills = [
  {
    id: "wechat-html",
    name: "公众号排版 HTML",
    category: "content",
    token: "H",
    desc: "把长文排成可预览、可复制、适合公众号发布的 HTML。",
    previewTitle: "公众号 HTML 排版",
    previewCopy:
      "先给核心判断，再用小标题、引文、重点句和行动建议分层，最后输出可交付的公众号 HTML 结构。",
    tags: ["公众号", "HTML", "排版"],
    meta: [
      ["调用内容", "标题、正文、重点句、引文、CTA"],
      ["交付格式", "可复制 HTML + 发布前审核清单"],
      ["适用场景", "公众号长文、品牌专栏、知识产品文章"],
    ],
  },
  {
    id: "rewrite",
    name: "洗稿 / 改写",
    category: "content",
    token: "W",
    desc: "保留观点和证据，重写表达、节奏和平台语气。",
    previewTitle: "洗稿改写草案",
    previewCopy:
      "同一套观点可以改成三种表达：深度分析版、社媒短句版、短视频口播版，内容边界仍回到知识库校验。",
    tags: ["改写", "语气", "去重"],
    meta: [
      ["调用内容", "原文观点、案例证据、目标平台语气"],
      ["交付格式", "改写稿 + 差异说明 + 禁用表达检查"],
      ["适用场景", "旧文重发、跨平台改写、表达降重"],
    ],
  },
  {
    id: "moments",
    name: "写朋友圈",
    category: "content",
    token: "F",
    desc: "把观点拆成短句、故事、钩子和轻 CTA。",
    previewTitle: "朋友圈内容草案",
    previewCopy:
      "真正能长期复用的 IP 内容，不是临时写一条朋友圈，而是每次输出都能回到同一套知识库、同一套判断标准和同一组 Skill。",
    tags: ["朋友圈", "观点", "轻 CTA"],
    meta: [
      ["调用内容", "IP观点、生活化案例、成交承接边界"],
      ["交付格式", "短句版、故事版、成交版"],
      ["适用场景", "私域触达、活动预热、内容复用"],
    ],
  },
  {
    id: "spoken",
    name: "口播稿",
    category: "content",
    token: "S",
    desc: "输出开场、主体、转折、结尾和字幕节奏。",
    previewTitle: "口播稿片段",
    previewCopy:
      "开场先指出卡点：很多 IP 做内容卡住，不是没观点，而是没有把观点、案例和成交动作放进同一个脚本。",
    tags: ["口播", "字幕", "视频号"],
    meta: [
      ["调用内容", "选题、观点、案例、镜头语气"],
      ["交付格式", "口播稿 + 字幕节奏 + B-roll建议"],
      ["适用场景", "视频号、抖音、小红书视频"],
    ],
  },
  {
    id: "strategy",
    name: "战略和决策",
    category: "decision",
    token: "D",
    desc: "把市场、产品、渠道和组织动作变成判断表。",
    previewTitle: "战略判断板",
    previewCopy:
      "先判断客户当前最缺的是声量、信任还是转化，再决定内容是做认知、案例，还是成交承接。",
    tags: ["战略", "决策", "咨询"],
    meta: [
      ["调用内容", "市场现状、客户阶段、产品约束"],
      ["交付格式", "判断表 + 选项优先级 + 风险提示"],
      ["适用场景", "业务决策、产品定位、内容战略"],
    ],
  },
  {
    id: "ppt",
    name: "PPT",
    category: "content",
    token: "P",
    desc: "一页一论断，生成页标题、要点和讲稿。",
    previewTitle: "PPT 页文案",
    previewCopy:
      "第一页：IP 不是人设包装，而是客户信任系统。正文保留三条证据和一个行动建议。",
    tags: ["PPT", "页文案", "讲稿"],
    meta: [
      ["调用内容", "主题、页数、受众、演讲目标"],
      ["交付格式", "大纲 + 逐页文案 + 讲稿"],
      ["适用场景", "路演、培训、方案汇报"],
    ],
  },
  {
    id: "custom",
    name: "客户定制包",
    category: "decision",
    token: "C",
    desc: "按客户行业、案例、禁用表达和交付格式扩展 Skill。",
    previewTitle: "客户定制 Skill",
    previewCopy:
      "定制层先接入客户真实资料，再补行业术语、案例边界、审核规则和专属输出模板。",
    tags: ["定制", "知识库", "审核"],
    meta: [
      ["调用内容", "客户资料、行业术语、案例边界"],
      ["交付格式", "专属 Skill 包 + 审核规则"],
      ["适用场景", "客户长期代运营、企业知识资产"],
    ],
  },
];

const knowledgeItems = [
  {
    id: "person",
    title: "人物与观点库",
    desc: "主张、经历、表达习惯、禁用词",
    copy: "收录 IP 的核心主张、个人经历、表达习惯和禁用词，供所有内容 Skill 调用时统一口径。",
    meta: [
      ["资料数", "42 条"],
      ["最近更新", "今天"],
      ["可调用 Skill", "朋友圈、口播稿、公众号 HTML"],
    ],
  },
  {
    id: "product",
    title: "产品与服务库",
    desc: "交付内容、适合人群、转化边界",
    copy: "沉淀产品版本、交付范围、适合人群、成交边界和常见异议，避免内容承诺过度。",
    meta: [
      ["资料数", "18 条"],
      ["最近更新", "昨天"],
      ["可调用 Skill", "战略和决策、PPT、朋友圈"],
    ],
  },
  {
    id: "case",
    title: "案例与素材库",
    desc: "客户故事、证据片段、图片视频原料",
    copy: "把客户故事、证明片段、截图素材和可公开引用内容归档，生成时优先引用已授权素材。",
    meta: [
      ["资料数", "73 条"],
      ["最近更新", "2 小时前"],
      ["可调用 Skill", "公众号 HTML、口播稿、素材生成"],
    ],
  },
  {
    id: "research",
    title: "行业与研究库",
    desc: "市场背景、竞品口径、趋势资料",
    copy: "用于战略判断和内容背景补充，包含行业趋势、竞品表达、用户痛点和研究摘录。",
    meta: [
      ["资料数", "31 条"],
      ["最近更新", "本周"],
      ["可调用 Skill", "战略和决策、PPT、洗稿"],
    ],
  },
];

const assets = [
  {
    id: "cover",
    type: "image",
    title: "知识库封面图",
    src: "./assets/knowledge-scene.png",
    desc: "用于公众号封面和长图首屏，表现资料入库、检索和内容生产场景。",
    prompt: "真实办公场景，人物整理资料，知识库归档，可检索内容资产，干净明亮。",
  },
  {
    id: "matrix",
    type: "image",
    title: "Skill矩阵图",
    src: "./assets/skill-matrix.png",
    desc: "用于展示 Skill 库能力矩阵，强调公众号、朋友圈、口播、PPT 等能力组合。",
    prompt: "深色控制台，人物指向流程图，Skill 矩阵，专业自动化工作台。",
  },
  {
    id: "release",
    type: "video",
    title: "交付验证短视频封面",
    src: "./assets/release-scene.png",
    desc: "用于视频素材缩略图，展示测试、校验、发布后的成功交付状态。",
    prompt: "视频封面，工作台屏幕上有绿色完成状态，验证通过，再交付。",
  },
  {
    id: "storyboard",
    type: "video",
    title: "口播分镜缩略图",
    src: "./assets/skill-matrix.png",
    desc: "用于口播稿视频分镜，表现知识库检索、Skill 执行、结果审核三段式流程。",
    prompt: "三段式分镜，知识检索，Skill执行，结果审核，适合短视频口播。",
  },
];

const mediaModes = {
  image: {
    label: "Image generation",
    name: "图片生成",
    desc: "生成封面图、海报图、长图首屏和局部重绘素材。",
  },
  video: {
    label: "Video generation",
    name: "视频生成",
    desc: "生成视频封面、分镜缩略图、B-roll 方向和字幕节奏。",
  },
};

const views = {
  "ai-chat": ["AI CHAT", "AI对话工作台"],
  knowledge: ["KNOWLEDGE BASE", "知识库"],
  skills: ["SKILL LIBRARY", "Skill库"],
  assets: ["ASSET LIBRARY", "素材库"],
};

let queueItems = [
  {
    id: "wechat-html",
    title: "公众号长文 HTML",
    desc: "已完成结构、引文和重点句标记。",
    state: "待审核",
    skillId: "wechat-html",
    steps: ["检索文章母版", "调用公众号 HTML Skill", "生成排版稿", "等待人工审核"],
    content: ["标题：把 IP 知识库变成内容生产系统", "结构：核心判断、案例证据、方法步骤、行动建议", "附件：HTML 排版片段、发布前检查清单"],
  },
  {
    id: "moments",
    title: "朋友圈 7 条",
    desc: "观点、故事、成交承接三种版本。",
    state: "草案",
    skillId: "moments",
    steps: ["读取人物观点库", "调用写朋友圈 Skill", "生成 7 条草案", "完成成功展示"],
    content: ["观点版：内容不是临时发挥，而是知识资产的复用。", "故事版：同一个客户案例可以拆出三条不同朋友圈。", "成交版：先让客户看到体系，再承接咨询动作。"],
  },
  {
    id: "spoken",
    title: "口播稿 3 条",
    desc: "含字幕节奏和镜头切分。",
    state: "草案",
    skillId: "spoken",
    steps: ["读取案例素材", "调用口播稿 Skill", "生成脚本和字幕", "同步视频素材方向"],
    content: ["开场：很多 IP 不是没观点，而是没有内容调用系统。", "中段：知识库负责统一口径，Skill 负责按渠道输出。", "结尾：先把资料入库，再谈批量生产。"],
  },
  {
    id: "ppt",
    title: "PPT 大纲",
    desc: "12 页，一页一论断。",
    state: "待补案例",
    skillId: "ppt",
    steps: ["识别汇报目标", "调用 PPT Skill", "生成 12 页大纲", "提示补充客户案例"],
    content: ["第一页：IP 不是人设包装，而是客户信任系统。", "第二页：知识库解决口径一致，Skill 解决渠道适配。", "第三页：素材库负责让内容可视化和可下载。"],
  },
  {
    id: "media",
    title: "图片 / 视频素材",
    desc: "封面提示词、分镜、B-roll 清单。",
    state: "素材",
    skillId: "moments",
    steps: ["读取文章主题", "生成图片封面", "生成视频分镜", "进入素材库可下载"],
    content: ["图片：知识库封面图、Skill 矩阵图。", "视频：交付验证封面、口播分镜缩略图。", "操作：素材库可切换图片/视频并下载。"],
  },
];

const skillGrid = document.querySelector("#skillGrid");
const queueList = document.querySelector("#queueList");
const previewTitle = document.querySelector("#previewTitle");
const previewCopy = document.querySelector("#previewCopy");
const previewTags = document.querySelector("#previewTags");
const selectedSkillName = document.querySelector("#selectedSkillName");
const selectedSkillDesc = document.querySelector("#selectedSkillDesc");
const selectedMediaName = document.querySelector("#selectedMediaName");
const selectedMediaDesc = document.querySelector("#selectedMediaDesc");
const railSkillName = document.querySelector("#railSkillName");
const railSkillCopy = document.querySelector("#railSkillCopy");
const invokeSkillButton = document.querySelector("#invokeSkill");
const composer = document.querySelector("#composer");
const promptInput = document.querySelector("#promptInput");
const viewEyebrow = document.querySelector("#viewEyebrow");
const viewTitle = document.querySelector("#viewTitle");
const chatConsole = document.querySelector("#ai-chat");
const processSteps = document.querySelector("#processSteps");
const knowledgeGrid = document.querySelector("#knowledgeGrid");
const knowledgeDetailLabel = document.querySelector("#knowledgeDetailLabel");
const knowledgeDetailTitle = document.querySelector("#knowledgeDetailTitle");
const knowledgeDetailCopy = document.querySelector("#knowledgeDetailCopy");
const knowledgeMeta = document.querySelector("#knowledgeMeta");
const skillDetailLabel = document.querySelector("#skillDetailLabel");
const skillDetailTitle = document.querySelector("#skillDetailTitle");
const skillDetailCopy = document.querySelector("#skillDetailCopy");
const skillMeta = document.querySelector("#skillMeta");
const assetTypeLabel = document.querySelector("#assetTypeLabel");
const assetTitle = document.querySelector("#assetTitle");
const assetDesc = document.querySelector("#assetDesc");
const assetPreviewImage = document.querySelector("#assetPreviewImage");
const assetDownload = document.querySelector("#assetDownload");
const assetCopy = document.querySelector("#assetCopy");
const assetGallery = document.querySelector("#assetGallery");
const queueDetailTitle = document.querySelector("#queueDetailTitle");
const queueDetailCopy = document.querySelector("#queueDetailCopy");
const queueDetailContent = document.querySelector("#queueDetailContent");
const queueOpenResult = document.querySelector("#queueOpenResult");

let activeSkill = "moments";
let activeMedia = "image";
let activeSkillFilter = "all";
let activeKnowledge = "person";
let activeAsset = "cover";
let activeQueue = "moments";

function getSkill(skillId) {
  return skills.find((skill) => skill.id === skillId) || skills[0];
}

function getQueue(queueId) {
  return queueItems.find((item) => item.id === queueId) || queueItems[0];
}

function renderMeta(target, rows) {
  target.innerHTML = rows
    .map(([label, value]) => `<div><dt>${label}</dt><dd>${value}</dd></div>`)
    .join("");
}

function renderProcess(steps) {
  processSteps.innerHTML = steps
    .map(
      (step) => `
        <li class="done">
          <strong>${step}</strong>
          <span>已完成，结果可在右侧生成队列查看。</span>
        </li>
      `,
    )
    .join("");
}

function renderSkills(filter = activeSkillFilter) {
  const visibleSkills =
    filter === "all"
      ? skills
      : skills.filter((skill) => skill.category === filter);

  skillGrid.innerHTML = visibleSkills
    .map(
      (skill) => `
        <button
          class="skill-card ${skill.id === activeSkill ? "active" : ""}"
          type="button"
          data-skill="${skill.id}"
        >
          <span class="skill-token">${skill.token}</span>
          <h3>${skill.name}</h3>
          <p>${skill.desc}</p>
        </button>
      `,
    )
    .join("");
}

function renderQueue() {
  queueList.innerHTML = queueItems
    .map(
      (item) => `
        <button class="queue-item ${item.id === activeQueue ? "active" : ""}" type="button" data-queue="${item.id}">
          <span>
            <strong>${item.title}</strong>
            <small>${item.desc}</small>
          </span>
          <span class="queue-badge">${item.state}</span>
        </button>
      `,
    )
    .join("");
}

function setPreview(skillId) {
  const selectedSkill = getSkill(skillId);
  activeSkill = selectedSkill.id;

  previewTitle.textContent = selectedSkill.previewTitle;
  previewCopy.textContent = selectedSkill.previewCopy;
  previewTags.innerHTML = selectedSkill.tags
    .map((tag) => `<span>${tag}</span>`)
    .join("");
  selectedSkillName.textContent = selectedSkill.name;
  selectedSkillDesc.textContent = selectedSkill.desc;
  railSkillName.textContent = selectedSkill.name;
  railSkillCopy.textContent = selectedSkill.desc;
  skillDetailLabel.textContent = selectedSkill.category === "decision" ? "Decision skill" : "Content skill";
  skillDetailTitle.textContent = selectedSkill.name;
  skillDetailCopy.textContent = selectedSkill.previewCopy;
  renderMeta(skillMeta, selectedSkill.meta);

  document.querySelectorAll(".skill-card").forEach((card) => {
    card.classList.toggle("active", card.dataset.skill === activeSkill);
  });
}

function setKnowledge(knowledgeId) {
  const selected = knowledgeItems.find((item) => item.id === knowledgeId) || knowledgeItems[0];
  activeKnowledge = selected.id;
  knowledgeDetailLabel.textContent = "Knowledge preview";
  knowledgeDetailTitle.textContent = selected.title;
  knowledgeDetailCopy.textContent = selected.copy;
  renderMeta(knowledgeMeta, selected.meta);

  document.querySelectorAll(".knowledge-card").forEach((card) => {
    card.classList.toggle("active", card.dataset.knowledge === activeKnowledge);
  });
}

function renderAssetGallery() {
  const visibleAssets = assets.filter((asset) => asset.type === activeMedia);
  if (!visibleAssets.some((asset) => asset.id === activeAsset)) {
    activeAsset = visibleAssets[0].id;
  }

  assetGallery.innerHTML = visibleAssets
    .map(
      (asset) => `
        <button class="asset-thumb ${asset.id === activeAsset ? "active" : ""}" type="button" data-asset="${asset.id}">
          <img src="${asset.src}" alt="${asset.title}缩略图" />
          <span>${asset.title}</span>
        </button>
      `,
    )
    .join("");
}

function setAsset(assetId) {
  const selected = assets.find((asset) => asset.id === assetId) || assets[0];
  activeAsset = selected.id;
  assetTypeLabel.textContent = mediaModes[selected.type].label;
  assetTitle.textContent = selected.title;
  assetDesc.textContent = selected.desc;
  assetPreviewImage.src = selected.src;
  assetPreviewImage.alt = selected.title;
  assetDownload.href = selected.src;
  assetDownload.textContent = selected.type === "video" ? "下载缩略图" : "下载素材";

  document.querySelectorAll(".asset-thumb").forEach((thumb) => {
    thumb.classList.toggle("active", thumb.dataset.asset === activeAsset);
  });
}

function setMediaMode(mode) {
  const media = mediaModes[mode] || mediaModes.image;
  activeMedia = mode;
  selectedMediaName.textContent = media.name;
  selectedMediaDesc.textContent = media.desc;

  document.querySelectorAll("[data-media]").forEach((button) => {
    button.classList.toggle("active", button.dataset.media === activeMedia);
  });
  document.querySelectorAll('[data-tool="image"], [data-tool="video"]').forEach((button) => {
    button.classList.toggle("active", button.dataset.tool === activeMedia);
  });
  document.querySelectorAll('[data-attach="image"], [data-attach="video"]').forEach((button) => {
    button.classList.toggle("active", button.dataset.attach === activeMedia);
  });

  renderAssetGallery();
  setAsset(activeAsset);
}

function setQueue(queueId) {
  const selected = getQueue(queueId);
  const selectedSkill = getSkill(selected.skillId);
  activeQueue = selected.id;
  activeSkill = selectedSkill.id;
  queueDetailTitle.textContent = selected.title;
  queueDetailCopy.textContent = selected.desc;
  queueDetailContent.innerHTML = selected.content
    .map((line) => `<p>${line}</p>`)
    .join("");
  renderProcess(selected.steps);
  setPreview(selectedSkill.id);
  renderQueue();
}

function setView(viewId) {
  const [eyebrow, title] = views[viewId] || views["ai-chat"];
  viewEyebrow.textContent = eyebrow;
  viewTitle.textContent = title;

  document.querySelectorAll(".nav-item").forEach((item) => {
    item.classList.toggle("active", item.dataset.view === viewId);
  });

  chatConsole.classList.toggle("is-hidden", viewId !== "ai-chat");
  document.querySelectorAll(".section-block").forEach((section) => {
    section.classList.toggle("active-view", section.id === viewId);
  });
  resetScroll();
  window.requestAnimationFrame(resetScroll);
  window.setTimeout(resetScroll, 60);
}

function resetScroll() {
  window.scrollTo(0, 0);
}

function appendAssistantResult(prompt) {
  const selectedSkill = getSkill(activeSkill);
  const media = mediaModes[activeMedia];
  const newItem = {
    id: `task-${Date.now()}`,
    title: selectedSkill.previewTitle,
    desc: `${selectedSkill.name} + ${media.name}，已生成可审核结果。`,
    state: "新任务",
    skillId: selectedSkill.id,
    steps: ["读取知识库上下文", `调用 ${selectedSkill.name}`, `补充 ${media.name}`, "成功展示结果"],
    content: [
      `用户任务：${prompt}`,
      `执行结果：已生成「${selectedSkill.previewTitle}」。`,
      `素材动作：同步生成「${media.name}」方向，可进入素材库查看缩略图。`,
    ],
  };
  queueItems = [newItem, ...queueItems];

  const message = document.createElement("div");
  message.className = "message assistant generated";
  const avatar = document.createElement("span");
  avatar.className = "avatar";
  avatar.textContent = "AI";
  const content = document.createElement("div");
  const title = document.createElement("strong");
  title.textContent = "生成成功";
  const copy = document.createElement("p");
  copy.textContent = `已完成任务：“${prompt}”。右侧生成队列已新增任务，点击即可查看完整内容。`;
  content.append(title, copy);
  message.append(avatar, content);

  const panel = document.querySelector(".conversation-panel");
  panel.insertBefore(message, panel.querySelector(".process-board"));
  renderQueue();
  setQueue(newItem.id);
}

document.querySelectorAll(".nav-item").forEach((item) => {
  item.addEventListener("click", (event) => {
    event.preventDefault();
    setView(item.dataset.view);
    history.replaceState(null, "", `#${item.dataset.view}`);
  });
});

document.querySelectorAll("[data-filter]").forEach((button) => {
  button.addEventListener("click", () => {
    activeSkillFilter = button.dataset.filter;
    document.querySelectorAll("[data-filter]").forEach((segment) => {
      segment.classList.toggle("active", segment === button);
    });
    renderSkills(activeSkillFilter);
    setPreview(activeSkill);
  });
});

document.querySelectorAll("[data-media]").forEach((button) => {
  button.addEventListener("click", () => setMediaMode(button.dataset.media));
});

document.querySelectorAll(".tool-chip, .tool-card").forEach((button) => {
  button.addEventListener("click", () => {
    const mode = button.dataset.attach || button.dataset.tool;
    if (mode === "image" || mode === "video") {
      setMediaMode(mode);
      return;
    }
    button.classList.toggle("active");
  });
});

knowledgeGrid.addEventListener("click", (event) => {
  const card = event.target.closest(".knowledge-card");
  if (!card) return;
  setKnowledge(card.dataset.knowledge);
});

skillGrid.addEventListener("click", (event) => {
  const card = event.target.closest(".skill-card");
  if (!card) return;
  setPreview(card.dataset.skill);
});

assetGallery.addEventListener("click", (event) => {
  const thumb = event.target.closest(".asset-thumb");
  if (!thumb) return;
  setAsset(thumb.dataset.asset);
});

queueList.addEventListener("click", (event) => {
  const item = event.target.closest(".queue-item");
  if (!item) return;
  setQueue(item.dataset.queue);
});

invokeSkillButton.addEventListener("click", () => {
  const selectedSkill = getSkill(activeSkill);
  const queued = {
    id: `invoke-${Date.now()}`,
    title: `调用 ${selectedSkill.name}`,
    desc: "已读取知识库上下文，准备生成可审核草案。",
    state: "运行中",
    skillId: selectedSkill.id,
    steps: ["读取知识库上下文", `调用 ${selectedSkill.name}`, "生成草案", "等待人工审核"],
    content: ["任务已进入执行队列。", `当前 Skill：${selectedSkill.name}`, "下一步：完成后会展示成功结果。"],
  };
  queueItems = [queued, ...queueItems];
  renderQueue();
  setQueue(queued.id);
});

queueOpenResult.addEventListener("click", () => {
  setView("ai-chat");
  history.replaceState(null, "", "#ai-chat");
});

assetCopy.addEventListener("click", () => {
  const selected = assets.find((asset) => asset.id === activeAsset) || assets[0];
  if (navigator.clipboard) {
    navigator.clipboard.writeText(selected.prompt).catch(() => {});
  }
  assetCopy.textContent = "已复制";
  window.setTimeout(() => {
    assetCopy.textContent = "复制提示词";
  }, 1200);
});

composer.addEventListener("submit", (event) => {
  event.preventDefault();
  const prompt = promptInput.value.trim();
  if (!prompt) {
    promptInput.focus();
    return;
  }
  appendAssistantResult(prompt);
  promptInput.value = "";
});

const initialHash = window.location.hash.replace("#", "");
setView(views[initialHash] ? initialHash : "ai-chat");
renderSkills();
renderQueue();
setKnowledge(activeKnowledge);
setPreview(activeSkill);
setMediaMode(activeMedia);
setQueue(activeQueue);
window.addEventListener("load", () => {
  resetScroll();
  window.setTimeout(resetScroll, 60);
});

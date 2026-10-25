const matches = [
  {
    name: "林澈",
    role: "LLM Infra / Agent 资深工程师",
    type: "senior",
    score: 92,
    avatar: "./assets/avatar-lin.png",
    summary: "在做多 Agent 编排、长期记忆和评估系统，偏爱能把 Demo 推到生产的人。",
    tags: ["Agent Memory", "Eval", "vLLM"],
    ice: "你们都关注 Agent memory，可从“长期记忆如何做回归评估”开聊。",
  },
  {
    name: "许知遥",
    role: "后端工程师 · AI 进阶",
    type: "growth",
    score: 88,
    avatar: "./assets/avatar-xu.png",
    summary: "从高并发后端转向 RAG 应用，正在补向量检索、重排和可观测性。",
    tags: ["RAG", "Postgres", "Tracing"],
    ice: "她最近在做 RAG 压测，可以问问 chunk 策略和召回指标。",
  },
  {
    name: "陈砚",
    role: "AI 产品工程师",
    type: "growth",
    score: 84,
    avatar: "./assets/avatar-chen.png",
    summary: "擅长把模型能力包装成可用工作流，想找一个稳定 Demo 共创伙伴。",
    tags: ["Workflow", "OpenAI API", "UX"],
    ice: "你们都重视工程化，可从“AI 产品怎样避免玩具化”切入。",
  },
  {
    name: "Mira",
    role: "研究型工程师 · 多模态",
    type: "senior",
    score: 81,
    avatar: "./assets/avatar-mira.png",
    summary: "关注 VLM、数据闭环和论文复现，周末会组织小型 reading group。",
    tags: ["VLM", "Paper", "Dataset"],
    ice: "她在组织多模态论文局，可以带一个你想复现的 paper 过去。",
  },
  {
    name: "郝远",
    role: "全栈开发 · AI 入门",
    type: "learn",
    score: 77,
    avatar: "./assets/avatar-hao.png",
    summary: "有完整 Web 工程经验，正在找 AI API 入门路径和项目练手机会。",
    tags: ["Next.js", "API", "Starter"],
    ice: "他想做第一个 AI 项目，可以推荐一个可上线的小需求。",
  },
  {
    name: "温屿",
    role: "数据工程师 · MLOps 进阶",
    type: "growth",
    score: 75,
    avatar: "./assets/avatar-wen.png",
    summary: "长期做数据管道，现在想把模型监控、Prompt 版本和离线评测串起来。",
    tags: ["MLOps", "Pipeline", "Prompt Ops"],
    ice: "你们都关心可维护性，可聊 Prompt 版本和模型监控怎么落表。",
  },
];

const sessions = [
  {
    title: "Agent 记忆系统拆解夜",
    desc: "6 人小局，讨论长期记忆、召回策略、评估集和回归测试。",
    meta: ["今晚 21:00", "资深优先", "还差 2 人"],
    count: "6/8",
  },
  {
    title: "RAG 入门到可上线",
    desc: "面向后端和全栈开发，现场拆一个可部署的检索增强应用。",
    meta: ["周六", "进阶/入门", "Demo 共创"],
    count: "11/16",
  },
  {
    title: "AI 简历与项目互评",
    desc: "互相看 GitHub、博客和项目说明，重点优化可信技术信号。",
    meta: ["周日", "求职/转型", "作品验证"],
    count: "9/12",
  },
];

const matchGrid = document.querySelector("#matchGrid");
const sessionList = document.querySelector("#sessionList");
const segments = document.querySelectorAll(".segment");
const timeRange = document.querySelector("#timeRange");
const timeLabel = document.querySelector("#timeLabel");
const levelSelect = document.querySelector("#levelSelect");
const mentorToggle = document.querySelector("#mentorToggle");
const profileTitle = document.querySelector("#profileTitle");
const profileSummary = document.querySelector("#profileSummary");

function renderMatches(filter = "all") {
  const visible = filter === "all" ? matches : matches.filter((item) => item.type === filter);
  matchGrid.innerHTML = visible
    .map(
      (item) => `
        <article class="match-card">
          <img src="${item.avatar}" alt="${item.name} 的技术头像" />
          <div class="match-body">
            <div class="match-title">
              <div>
                <h3>${item.name}</h3>
                <p>${item.role}</p>
              </div>
              <span class="score">${item.score}%</span>
            </div>
            <p>${item.summary}</p>
            <div class="tags">${item.tags.map((tag) => `<span>${tag}</span>`).join("")}</div>
            <div class="icebreaker">${item.ice}</div>
            <button class="card-action" type="button">发送技术破冰</button>
          </div>
        </article>
      `,
    )
    .join("");
}

function renderSessions() {
  sessionList.innerHTML = sessions
    .map(
      (item) => `
        <article class="session-item">
          <div>
            <h3>${item.title}</h3>
            <p>${item.desc}</p>
            <div class="session-meta">${item.meta.map((meta) => `<span>${meta}</span>`).join("")}</div>
          </div>
          <div class="session-count">${item.count}</div>
        </article>
      `,
    )
    .join("");
}

function updateProfile() {
  const hours = timeRange.value;
  const level = levelSelect.value;
  const mentorCopy = mentorToggle.checked ? "接受导师型匹配" : "只看同级或项目型匹配";
  timeLabel.textContent = `${hours} 小时/周`;
  profileTitle.textContent = `${level} · RAG / Agent`;
  profileSummary.textContent = `每周 ${hours} 小时投入，${mentorCopy}，优先匹配能一起复盘架构、共建 Demo 的技术伙伴。`;
}

segments.forEach((button) => {
  button.addEventListener("click", () => {
    segments.forEach((item) => item.classList.remove("active"));
    button.classList.add("active");
    renderMatches(button.dataset.filter);
  });
});

[timeRange, levelSelect, mentorToggle].forEach((control) => {
  control.addEventListener("input", updateProfile);
  control.addEventListener("change", updateProfile);
});

renderMatches();
renderSessions();
updateProfile();

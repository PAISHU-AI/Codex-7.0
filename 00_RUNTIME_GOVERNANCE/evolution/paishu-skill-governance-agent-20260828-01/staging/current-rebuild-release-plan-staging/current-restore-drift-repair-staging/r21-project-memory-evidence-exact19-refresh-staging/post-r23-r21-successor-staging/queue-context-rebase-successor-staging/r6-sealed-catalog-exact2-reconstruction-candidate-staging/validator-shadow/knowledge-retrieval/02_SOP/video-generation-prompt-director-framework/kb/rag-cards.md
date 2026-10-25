# 视频生成提示词导演框架 RAG 卡片

## Card 1：什么时候使用视频生成提示词导演 SOP？

Q：什么时候用这个视频提示词 SOP？  
A：当用户需要把一句话、参考图、首尾帧、视频片段、音频或商业创意转化为可执行的视频生成提示词时使用。它适合处理文本生视频、参考图生视频、首尾帧控制、视频延长、视频编辑、音乐卡点、一镜到底和商业广告等任务。  
同义问法：视频提示词怎么写？怎么把创意变成视频生成指令？有参考图怎么写视频 prompt？  
元数据：{id: SOP-VIDEO-PROMPT-RAG-001 | owner: PAISHU | status: review | source: SOP-VIDEO-PROMPT-001 | tier: confidential}

## Card 2：视频提示词第一步为什么要做模式路由？

Q：视频提示词为什么不能直接写？  
A：因为不同输入模式的提示词逻辑不同。文本生视频要把抽象创意可视化；参考图生视频要明确继承与变化；首尾帧要设计中间过渡；音乐卡点要绑定节拍；视频延长要延续原片运动和风格。先做模式路由，才能避免把所有任务都写成同一种泛化 prompt。  
同义问法：视频生成前先判断什么？首尾帧和参考图有什么区别？音乐卡点提示词怎么规划？  
元数据：{id: SOP-VIDEO-PROMPT-RAG-002 | owner: PAISHU | status: review | source: SOP-VIDEO-PROMPT-001 | tier: confidential}

## Card 3：视频提示词的导演式创作内核是什么？

Q：视频提示词如何写得像导演，而不是堆关键词？  
A：先回答艺术哲学、导演哲学、镜头哲学、声音哲学、材质哲学和光影哲学，再落到视觉锚点、运动主轴、镜头路径、声音节奏和结尾收束。这样提示词会描述时间中的画面变化，而不是静态元素清单。  
同义问法：怎么让视频 prompt 有镜头感？怎么避免提示词只是元素罗列？视频生成怎么写运动和叙事？  
元数据：{id: SOP-VIDEO-PROMPT-RAG-003 | owner: PAISHU | status: review | source: SOP-VIDEO-PROMPT-001 | tier: confidential}

## Card 4：有素材时怎么写引用规则？

Q：用户给了图片、视频或音频，提示词里怎么引用？  
A：每个素材都要写清“素材 -> 用途 -> 必须保留 -> 可变化 -> 禁止变化”。例如图片可能是主体参考、风格参考、构图参考或场景参考；音频可能是节奏参考、情绪参考或台词参考。禁止只写“参考这些素材”。  
同义问法：参考图怎么写用途？多素材提示词怎么避免冲突？音频素材怎么写进视频 prompt？  
元数据：{id: SOP-VIDEO-PROMPT-RAG-004 | owner: PAISHU | status: review | source: SOP-VIDEO-PROMPT-001 | tier: confidential}

## Card 5：视频生成失败后怎么迭代？

Q：视频生成结果不稳定时怎么改提示词？  
A：先判断失败来源。主体不稳就强化主体锁和禁止变形；镜头乱就减少动作数量并明确唯一运动主轴；风格漂移就减少风格词，固定色彩、光源、材质和镜头语言；节奏不对就重写时间轴；素材冲突就重新分配素材用途。能力边界导致的失败不要继续堆 prompt，应改用分段生成、后期剪辑或人工处理。  
同义问法：视频 prompt 怎么二次优化？生成失败怎么修正？主体变形和镜头混乱怎么办？  
元数据：{id: SOP-VIDEO-PROMPT-RAG-005 | owner: PAISHU | status: review | source: SOP-VIDEO-PROMPT-001 | tier: confidential}

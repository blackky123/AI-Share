# 头脑风暴Skill研究依据

## 可迁移的公开方法

1. **The Virtual Roundtable: Multi-Agent Personas Simulating the Dynamics of Human Brainstorming**
   - 发散与收敛分离：先讨论/构思，后投票；构思阶段延迟判断。
   - Persona 具有专业、价值观、经验和思考方式；角色组合影响广度。
   - 私有思考、公开评论、正式提案三层输出。
   - Facilitator 监测参与平衡、主导声音、群体思维和锚定。
   - 配额控制单个角色的提案与投票影响；记录想法血缘。
   - 结论边界：论文案例和自评指标证明可行性，但不等于真实市场验证。
   - URL: https://arxiv.org/html/2606.05178

2. **Maestro: Learning to Collaborate via Conditional Listwise Policy Optimization for Multi-Agent LLMs**
   - 将并行探索与中央综合结构化解耦，避免过早共识和错误传播。
   - 对本Skill的直接启示：独立角色先探索，主会话后综合；不要让每个角色都承担评判和整合。
   - URL: https://arxiv.org/html/2511.06134v1

3. **ThinkTank**
   - 用项目→会议→轮次组织复杂协作；每轮由协调者摘要并生成下一轮任务。
   - Warm-up 让专家先读统一资料、抽取事实和缺口；支持短期/长期记忆与RAG。
   - URL: https://arxiv.org/html/2506.2931

4. **Applied Innovation Platform**
   - 角色分层：未来、同理、系统、交叉融合、运营、批评、编排。
   - 11阶段流程将发散、融合、现实校验、质量门禁和交付分开。
   - Critic 检查完整性、证据、虚构、表达和整合就绪度。
   - URL: https://github.com/robertholzer42-stack/applied-innovation-platform

5. **agent-team / GitHub社区案例**
   - 角色+工人模型、隔离工作区、并行执行、生命周期质量门禁。
   - 对本Skill的启示：角色任务应独立隔离，文件接力优于超长Prompt，主会话负责验收和合并。
   - URL: https://github.com/ruanyf/weekly/issues/9188

6. **BMad Method**
   - 用 agents、workflows、templates、tasks、checklists 模块化复杂流程。
   - 对本Skill的启示：角色卡、工作流、输出模板和检查清单应可组合，而不是写成一个不可拆的大Prompt。
   - URL: https://github.com/gmh5225/BMAD-METHOD/blob/main/docs/core-architecture.md

## 设计结论

- 角色数量不是越多越好：按问题复杂度、视角缺口和成本动态决定。
- 非对抗性不等于没有批评：批评放在发散之后，并以假设、风险和验证路径表达。
- 主会话的核心责任是保留来源与分歧、去重、交叉授粉、结构化收敛，不是替每个角色提前定方向。
- 创意质量不能由角色投票直接证明；必须转化为最小验证动作。
- 外部事实统一进入共享事实基础；角色不得各自把未经核验的搜索内容当作事实。

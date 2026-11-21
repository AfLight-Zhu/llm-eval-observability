# 架构设计

## 1. 分层结构

```mermaid
flowchart TD
    subgraph ENTRY["入口层 examples/ scripts/"]
        E[评测脚本 / Trace 诊断脚本]
    end
    subgraph CORE["编排层 core/"]
        D[Dataset 数据集管理]
        R[EvalRunner 评测运行器]
        J[Judge 评判器抽象]
    end
    subgraph DOMAIN["领域层"]
        M[metrics/ 指标<br/>命中率/MRR/忠实度/相关性]
        T[tracing/ 埋点与分析]
        P[report/ 报告导出]
    end
    subgraph BASE["基础设施层"]
        CF[config.py]
        ER[errors.py]
        MO[models.py]
    end
    E --> CORE
    R --> M & J
    E --> T & P
    CORE --> BASE
    DOMAIN --> BASE
```

- **入口层**：examples/ 与 scripts/ 是可运行演示，展示评测与诊断两条主线。
- **编排层**：Dataset 做数据校验与 JSON 往返，EvalRunner 把指标作用到数据集并汇总。
- **领域层**：metrics（指标计算）、tracing（埋点与分析）、report（导出）三类能力互不依赖。
- **基础设施层**：配置、类型化异常、pydantic 模型。

## 2. 数据流

### 评测流

```mermaid
flowchart LR
    JSON[评测数据集 JSON] --> D[Dataset 校验]
    D --> R[EvalRunner]
    R --> M[逐样本计算指标]
    M --> REPORT[EvalReport 汇总]
    REPORT --> J1[JSON 报告]
    REPORT --> H[HTML 报告<br/>内联 SVG 图]
```

### 可观测流

```mermaid
flowchart LR
    APP[RAG 应用] --> SP[Tracer.span 埋点]
    SP --> TR[Trace<br/>span/token/延迟]
    TR --> AN[TraceAnalyzer 诊断]
    AN --> RES[瓶颈 / 错误 / token 报告]
```

## 3. 关键设计决策

### 决策一：指标可插拔 + 注册表

所有指标实现 `Metric` 协议（`name` + `evaluate`），通过 `register()` 注册到全局表。
新增指标只需实现一个类并注册，运行器无需改动。运行前一次性校验指标名，避免"跑一半才失败"。

### 决策二：无人工标注的自动化评测

- **客观指标**（命中率、MRR）：只需文档 id 的相关性标注，无需逐条打分答案质量。
- **生成质量**（忠实度、相关性）：用 token 级字符串匹配做近似——忠实度=答案 token 被上下文支持的比例；
  相关性=问题与答案 token 的 Jaccard 相似度。零成本、可复现。
- **局限与扩展**：词面匹配无法捕捉同义改写。`core/judge.py` 定义了 `Judge` 协议作为扩展点，
  可替换为 LLM-as-judge（需 mock 保证离线），README 中如实说明。

### 决策三：忠实度与命中率的定义

- **Hit Rate@k**：top-k 中是否至少命中一个相关文档，单样本取 0/1，数据集取均值。
- **MRR**：第一个相关文档排名的倒数，未命中为 0，反映"相关文档排得有多靠前"。
- **Faithfulness**：对齐 RAGAs 定义——答案中的事实断言能被上下文支持的比例；
  本实现用 token 覆盖率近似"断言被支持"，是简化版而非等同实现。

### 决策四：Trace 数据结构定位瓶颈

`Span` 记录 `span_id/parent_id/start_ms/end_ms/tokens_in/tokens_out/status/attributes`。
`Tracer.span()` 是上下文管理器，进入/退出自动打时间戳，异常自动标记 `status=error`。
`TraceAnalyzer` 按延迟排序找最慢 span、筛选 error span、汇总 token，给出可读建议，
从而定位"哪一环拖慢（如 rerank 1.27s）或答错（如 parse_output 报错）"。

> 说明：metrics 的示例数据与 Trace 均为**示例/demo 数据**，非真实业务观测值。

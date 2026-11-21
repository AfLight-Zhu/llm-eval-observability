# 常见问题排查

## Q1：`No module named llm_eval`

源码在 `src/` 下，`pyproject.toml` 已配置 `pythonpath = ["src"]`。请在项目根目录运行 pytest；
若仍失败，执行 `pip install -e .` 以可编辑模式安装。

## Q2：忠实度/相关性分数偏低是否正常

正常。示例数据里部分样本的答案是"参考上下文改写"的，词面重合有限；
token 级匹配是近似方法，无法捕捉同义改写。README 已如实说明局限。真实生产建议接 LLM-as-judge。

## Q3：环境中有 langsmith 插件导致 pytest 启动报错

这是全局环境污染（如 `ModuleNotFoundError: httpx`），与本项目无关。
可安装对应缺失依赖（httpx/requests 等），或用 `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest` 禁用插件自动加载。

## Q4：设置 openai judge 后启动报错

这是 fail-fast：`LLMEVAL_JUDGE_PROVIDER=openai` 时必须提供 `LLMEVAL_JUDGE_API_KEY`。
演示与测试请保持默认 `rule`。注意：本项目当前只定义了 Judge 协议与规则实现，
真实 LLM judge 需自行实现协议（测试务必 mock）。

## Q5：报告 HTML 在哪

运行 `python examples/run_eval.py` 后输出到 `reports/`（已被 .gitignore 忽略）。
HTML 为自包含页面，内联 SVG 条形图，可直接用浏览器打开。

## Q6：CI 中 ruff 报风格错误

本地执行 `ruff check src tests --fix` 自动修复，再 `ruff check src tests` 确认。

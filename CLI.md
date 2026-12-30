# Codex CLI 配置与安装

只使用 Codex 云端时，请直接查看[云端工作偏好](README.md)。本文保留单独运行 Codex CLI 时使用的配置。

> **权限提示**　[config.toml](config.toml) 开启完全访问和免逐次审批。只在你信任、能隔离风险的个人环境中使用。请先检查文件内容。共享环境或需要保留权限策略时，只合并模型和协作设置。

## 配置 CLI 的参考指令

仅在需要配置 CLI 时使用这段话。

```text
请按 https://github.com/volipm/codex-config 的 CLI.md 和 config.toml 配置当前环境中的 Codex CLI。
先核对模型和思考强度是否可用，保留已有的无关设置。若模型已变，请先说明替代方案，保留子代理协作和上下文管理方式。
只在我明确要求的私人环境中启用完全访问。完成后请说明改了什么、验证了什么、哪些设置仍需在云端单独调整。
```

只查看当前配置可打开 [config.toml 原文](https://raw.githubusercontent.com/volipm/codex-config/main/config.toml)。

### 迁移步骤

1. 确认实际运行位置。Codex CLI 的用户配置路径为 `${CODEX_HOME:-$HOME/.codex}/config.toml`。仓库根目录的配置是样本，克隆本仓库不会自动启用它。
2. 检查当前客户端的模型列表和可选思考强度。原模型不可用时，先说明替代方案。保留未涉及的设置，不要把凭据、私有服务地址或本机的完整配置提交到仓库。
3. 在新环境按下节校验、安装。已有自定义配置时先备份，逐项合并，尤其注意 `developer_instructions` 和 `[agents]`。不要把两份 TOML 整段拼接。
4. 启动新会话，核对普通模式、`/plan` 和子代理设置。区分文件写入、客户端读取和云端实际可用的功能。没有验证的项目请明确标注。

## 安装 CLI 配置

在仓库目录中运行，需要 Python 3.11 或更新版本。先检查，再按需安装。脚本只填充缺失或空白的文件，保留已有的不同配置。

```sh
python3 install.py --check
python3 install.py --install
```

可选的 [focus.config.toml](focus.config.toml) 增加原始证据核对、反例检查和长日志筛选。需要时运行 `python3 install.py --install --focus`，再用 `codex --profile focus` 启动。该配置会覆盖同名指令，默认不启用。

如果要让后续手机任务复用文件，请在 [Codex Cloud 环境设置](https://learn.chatgpt.com/docs/environments/cloud-environments) 中准备并测试这份配置，选择「仅自己」，保存并发布。再从手机选择已发布的环境，新建任务核对。普通对话里修改文件不会更新已发布环境。云端并发额度、模型选项和审批仍受平台及账号策略控制。

## 换模型时改哪里

| 要调整的内容 | 在 `config.toml` 中查找 |
| --- | --- |
| 默认模型 | `model`。子代理没有单独指定模型，默认跟随主代理 |
| 普通模式与计划模式 | `model_reasoning_effort` 和 `plan_mode_reasoning_effort` |
| 子代理思考强度 | `[agents]` 下的 `default_subagent_reasoning_effort` |
| 并发上限 | `[agents]` 下的 `max_concurrent_threads_per_session`，主代理另算 |

只换模型名称时改 `model` 一处。如果支持的档位也变了，分别核对普通模式、计划模式和子代理。使用可选的 `focus` 时也要检查其中的计划模式。上下文容量和自动压缩阈值沿用模型默认值。

## 希望长期保留的工作方式

- 并发数是上限。简单任务直接完成，有独立分工或复核价值时再调用子代理。
- 独立分析只提供原始材料、任务边界和验收标准。先分别得出判断，再比较证据。
- 接手工作优先用交接摘要。确实依赖完整历史、工具也支持时，才复制对话。子代理创建后的新消息各自独立。
- 处理长日志先检索关键行再读前后文。遇到截断回查原文，重要结论用证据或测试核对。

参考 [模型与思考强度](https://learn.chatgpt.com/docs/models) · [配置参数](https://learn.chatgpt.com/docs/config-file/config-reference) · [子代理](https://learn.chatgpt.com/docs/agent-configuration/subagents)

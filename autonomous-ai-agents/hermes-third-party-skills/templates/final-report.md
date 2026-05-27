# Final Report Template

## Standard install report

```text
已完成：<skill-name>

- 来源：<repo-url or identifier>
- 安装方式：<Skills Hub / copied repo dir / copied root skill / raw SKILL.md fallback>
- 安装位置：~/.hermes/skills/<skill-name>/
- 验证：<skill_view('<skill-name>') succeeded; optional CLI result>
- 未安装：<other skills in repo, if any, or none known>
```

## Troubleshooting report

```text
未能完成安装：<skill-name>

- 已尝试：<steps>
- 失败点：<error/timeout/missing layout>
- 当前状态：<partial files or none>
- 建议下一步：<specific fallback or clarification needed>
```

## Multi-skill repo report

```text
已安装 <n> 个 skill：<skill-a>, <skill-b>, ...

- 来源：<repo-url>
- 安装方式：<copy root dirs / Skills Hub identifiers>
- 验证：每个 skill 均已通过 skill_view() / 或列出失败项
- 未安装：<remaining discovered skills>
```

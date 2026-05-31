<div align="center">
  <h1>📋 wfmd</h1>
  <p><strong>Workflow Markdown Parser & Reporter</strong></p>
  <p>Parse structured markdown task lists → Generate actionable progress reports</p>
  <p>
    <img src="https://img.shields.io/badge/python-3.10+-blue.svg" alt="Python 3.10+">
    <img src="https://img.shields.io/badge/license-MIT-green.svg" alt="MIT License">
    <img src="https://img.shields.io/badge/status-alpha-orange.svg" alt="Alpha">
  </p>
</div>

---

## 🎯 What is wfmd?

**wfmd** is a lightweight CLI tool that parses structured markdown task lists — checklists organized under headings — and generates clear, actionable workflow reports.

If you already use markdown to track tasks (in sprint planning, project docs, or even daily notes), wfmd gives you instant visibility into your progress without switching tools.

### Why?

Most teams document workflows in markdown — specs, task lists, sprint backlogs. But markdown is static. You write it, you read it, but you can't easily _query_ it.

wfmd fixes that. One command turns your markdown task list into:

- 📊 **Progress dashboard** — emoji-rich, readable at a glance
- 📄 **JSON export** — for CI pipelines or dashboards
- 📝 **Markdown report** — commit back to your repo as a living document

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| ✅ Parse structured markdown | Headings → Phases, Checklist items → Tasks |
| 🏷️ Metadata extraction | Priority `(high)`, Assignee `@user`, Tags `#tag` |
| 🚫 Blocked task detection | `[!]` marks blocked items |
| 📊 Multiple output formats | Text (emoji), JSON, Markdown |
| 📈 Progress calculation | Per-phase and overall percentages |
| ⚡ Batch processing | `wfmd *.md` processes all files |
| 🔌 CI-friendly | JSON output for pipeline integration |

---

## 🚀 Quick Start

```bash
# Install
pip install wfmd

# Or run directly
python -m wfmd.cli tasks.md

# See progress at a glance
wfmd tasks.md --summary

# Export as JSON
wfmd tasks.md --format json > report.json

# Generate markdown report
wfmd tasks.md --format markdown > progress-report.md

# Batch process
wfmd examples/*.md
```

---

## 📝 Input Format

wfmd parses standard markdown with a simple convention:

```markdown
# Project Title

## Phase Name
- [x] Completed task
- [ ] Pending task (high) @assignee #tag
- [/] In progress
- [!] Blocked task
```

### Supported Metadata

| Syntax | Example | Meaning |
|--------|---------|---------|
| `(high)` / `(medium)` / `(low)` | `- [ ] Fix bug (high)` | Priority |
| `@user` | `- [ ] Write test @alice` | Assignee |
| `#tag` | `- [ ] Refactor #backend` | Tag/Category |
| `[x]` | `- [x] Done` | Completed |
| `[/]` | `- [/] Working on it` | In Progress |
| `[!]` | `- [!] Blocked` | Blocked |

---

## 📋 Example

Input (`sprint.md`):

```markdown
# Sprint 25

## Backend (high)
- [x] User list API #api
- [ ] Unit tests (high) @alice #test
- [ ] Fix NPE @bob #bug

## Frontend
- [x] User page refactor @charlie #vue
- [ ] Mobile layout (medium) @charlie #responsive
- [!] Data import — waiting for client
```

```bash
$ wfmd sprint.md
```

Output:

```
📋 Sprint 25
==================================================
进度: 2/6 (33.3%)

## Backend (high)  [1/3]
  ✅ User list API #api
  ⬜ Unit tests (high) @alice #test
  ⬜ Fix NPE @bob #bug

## Frontend  [1/3]
  ✅ User page refactor @charlie #vue
  🔄 Mobile layout (medium) @charlie #responsive
  🚫 Data import — waiting for client
```

---

## 🧪 Running Tests

```bash
pip install pytest
pytest tests/
```

---

## 🗺️ Roadmap

- [ ] Add `.wfmd/config.yaml` support for custom formats
- [ ] Timeline / Gantt view from date metadata
- [ ] HTML dashboard output for GitHub Pages
- [ ] VS Code extension for inline progress
- [ ] Integration with GitHub Projects API

---

## 🤝 Contributing

Contributions are welcome! This project is in early alpha, so feedback and ideas are especially valuable.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing`)
3. Commit your changes (`git commit -m "Add amazing feature"`)
4. Push to the branch (`git push origin feature/amazing`)
5. Open a Pull Request

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

<div align="center">
  <sub>Built with ❤️ for everyone who manages workflows in markdown</sub>
</div>

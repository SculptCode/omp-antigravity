# OMP for Antigravity

[English](#english) | [Türkçe](#türkçe)

---

<a id="english"></a>

**OMP for Antigravity** is an independent, native Antigravity plugin inspired by the architecture of [Oh My Pi (OMP)](https://github.com/can1357/oh-my-pi). It brings OMP-style zero-ceremony multi-agent orchestration, coupling-aware task decomposition, selective-disclosure skills, SQLite+FTS5 persistent memory with automatic turn-start recall, stage-boundary context handoffs, and lifecycle safety/loop-guard hooks to Antigravity—while running **100% natively** on Antigravity's own models, authentication, and execution environment.

> **Important:** This plugin does **not** launch OMP externally, proxy Antigravity accounts, or bypass any platform restrictions.

---

## Architecture Overview

| Component | Purpose | Implementation |
| :--- | :--- | :--- |
| **Core Rules** | Zero-ceremony autonomous routing, selective skill loading, parallel delegation, silent auto-save & verification | `rules/AGENTS.md` |
| **7 Specialized Subagents** | Orchestrator, Researcher, Planner, Developer, Reviewer, Debugger, Architect | `agents/omp-*.md` |
| **12 Selective Skills** | Progressive-disclosure runbooks loaded only when needed | `skills/*/SKILL.md` |
| **6 Workflows** | Stage-by-stage execution playbooks (linked as skill runbooks) | `workflows/*.md` |
| **Persistent Memory MCP** | Zero-dependency SQLite + FTS5 (`omp-antigravity_omp-memory`) with prefix search, scope normalization & secret redaction | `mcp_config.json`, `scripts/omp_memory_mcp.py`, `scripts/omp_memory_db.py` |
| **Lifecycle Hooks** | `SessionStart`, `PreToolUse` (secret guard, destructive cmd gate, 3x loop guard), `PostToolUse`, `PreInvocation` (auto FTS5 memory recall & loop alert) | `hooks.json`, `scripts/omp_hooks.py` |
| **Context Handoff CLI** | Stage-boundary handoff & spill log compaction (`--spill-file`) | `scripts/omp_context.py` |

See [Compatibility Matrix](references/compatibility-matrix.md) for a detailed feature-by-feature mapping against `oh-my-pi` source files and known platform limitations.

---

## Requirements

- **Antigravity** (App, IDE, or `agy` CLI)
- **Python 3.10+** (verified on Python 3.13.14 with built-in `sqlite3` FTS5 support; zero external pip packages required)

---

## Installation & Updates

### Option 1: Install from GitHub Clone (Recommended)
```bash
git clone https://github.com/SculptCode/omp-antigravity.git
cd omp-antigravity
python scripts/install_plugin.py
```
This installs the runtime plugin bundle to `~/.gemini/config/plugins/omp-antigravity` (`%USERPROFILE%\.gemini\config\plugins\omp-antigravity` on Windows) and validates all JSON manifests.

### Option 2: Install from Release Archive
Download `omp-antigravity-v<version>.zip` from GitHub Releases, extract it, and run:
```bash
python omp-antigravity/scripts/install_plugin.py
```

### Option 3: Install to a Custom Workspace
```bash
python scripts/install_plugin.py --target /path/to/workspace/.agents/plugins/omp-antigravity
```

### Packaging a Release
```bash
python scripts/package_release.py
```
Generates `dist/omp-antigravity-v<version>.zip` and its `.sha256` checksum. See [CONTRIBUTING.md](CONTRIBUTING.md) for development guidelines.

### Updating
Pull or edit the source repository and re-run `python scripts/install_plugin.py` (syncs files in-place without breaking running MCP directory handles on Windows). If the `omp-antigravity_omp-memory` MCP server is already running, restart it from **MCP Servers** in Antigravity settings so it picks up updated server code.

---

## Agents Reference

All custom subagents use the `omp-` prefix to avoid colliding with Antigravity built-in agents (`self`, `browser`, `research`, `deepagent`, `review-agent`):

- `omp-orchestrator`: Coordinates multi-track work, delegates to specialists, and synthesizes verified results.
- `omp-researcher`: Read-only codebase/docs investigator; locates symbols before reading.
- `omp-planner`: Read-only implementation planner (OMP Plan Mode discipline).
- `omp-developer`: Modular software implementer with explicit file ownership and test verification.
- `omp-reviewer`: 5-point code review & security auditor.
- `omp-debugger`: Root-cause investigator and regression-test fixer.
- `omp-architect`: System design, schema contracts, and ADR specialist.

---

## Skills Reference

1. `omp-core` — Master complexity classification & routing protocol
2. `agent-orchestration` — Multi-stage subagent pipelines
3. `task-decomposition` — Coupling-aware subtask splitting (OMP Auto-Parallel heuristic)
4. `subagent-delegation` — Subagent brief contracts & workspace isolation (`inherit` / `share` / `branch`)
5. `context-management` — Context protection, scratch offloading, and stage handoffs
6. `memory-management` — Persistent recall/store workflow via `omp-antigravity_omp-memory` MCP
7. `software-development` — Modular feature & refactor workflow
8. `code-review` — Diff & security audit checklist
9. `debugging` — Root-cause & loop-guard debugging
10. `research` — Evidence-first repository research
11. `verification` — End-to-end post-edit verification gate
12. `tool-management` — Safe tool selection, MCP hygiene, and error recovery

---

## Testing

Run the full unit and integration test suite:
```bash
python -m unittest discover -s tests -v
```

---

## Troubleshooting

- **Plugin not visible in UI immediately:** Antigravity's agent discovers new plugins on the next turn automatically; if `customization://omp-antigravity` shows "No plugin found" in the desktop UI, refresh the UI or restart the Antigravity app.
- **`omp-memory` MCP server fails to start:** Verify `python --version` works in your PATH and supports `sqlite3` FTS5 (`python -c "import sqlite3; sqlite3.connect(':memory:').execute('CREATE VIRTUAL TABLE t USING fts5(x)')"`).
- **Hook blocks a write to conversation scratch or memory:** `PreToolUse` blocks writes targeting `omp-memory` tools/files or conversation `artifactDirectoryPath/scratch/` if a secret pattern (e.g., `sk-...`, `ghp_...`, `AKIA...`, `Bearer ...`) is detected. Redact or remove the token before writing. Regular project files under workspace `scratch/` folders are not blocked.
- **Loop guard triggers (`OMP Loop Guard`):** You executed the exact same tool call with identical arguments 3+ times in a row. Change parameters or inspect the prior error output.

---

<a id="türkçe"></a>

## Türkçe Rehber

**OMP for Antigravity**, [Oh My Pi (OMP)](https://github.com/can1357/oh-my-pi) mimarisinden ilham alınarak Antigravity için sıfırdan geliştirilmiş bağımsız ve yerel (native) bir eklentidir. Harici OMP çalıştırmadan, Antigravity hesaplarını veya kısıtlamalarını aşmaya çalışmadan; tamamen Antigravity'nin kendi modelleri, kimlik doğrulaması ve resmi eklenti mekanizmaları (`rules`, `agents`, `skills`, `hooks`, `mcp_config.json`) üzerinde çalışır.

### Nasıl Çalışır? (Sıfır Komut / Tam Otonom)
Sohbette **"OMP kullan"**, **"alt-ajan aç"** veya **"belleğe kaydet"** yazmanıza gerek yoktur. Normal isteminizi yazdığınızda eklenti arka planda kendiliğinden devreye girer:
- **Otomatik Karmaşıklık Sınıflandırması & Paralel Yönlendirme:** Basit istekleri doğrudan çözer; çok adımlı veya çok modüllü görevlerde bağımlı ve bağımsız parçaları ayırarak `omp-researcher`, `omp-planner`, `omp-developer`, `omp-reviewer`, `omp-debugger`, `omp-architect` alt-ajanlarını paralel olarak çalıştırır.
- **Tur Başında Otomatik Bellek Hatırlama (`PreInvocation`):** Her kullanıcı isteminde (`invocationNum == 0`) proje kapsamındaki ilgili kararları, öğrenilen dersleri ve aktif görev durumunu SQLite + FTS5 veritabanından otomatik arayıp modele bağlam olarak ekler (aynı konuşmada tekrarları önler).
- **Sessiz Otomatik Kaydetme & Güvenlik:** Önemli mimari kararları, tercihleri ve çözülen hata derslerini gizli anahtarları (`sk-...`, `ghp_...`, `AKIA...`, `Bearer ...` vb.) otomatik maskeleyerek `omp-antigravity_omp-memory` içine kaydeder.
- **Yaşam Döngüsü Kancaları (`PreToolUse` / `PostToolUse`):** Yıkıcı kabuk komutlarında (`git push --force`, `rm -rf /` vb.) onay ister, belleğe gizli bilgi yazılmasını engeller ve art arda 3 kez aynı çağrı tekrarlanırsa döngü korumasıyla uyarır.

### Gereksinimler
- **Antigravity** (App, IDE veya `agy` CLI)
- **Python 3.10+** (`sqlite3` FTS5 destekli standart kurulum; harici pip paketi gerekmez)

### Kurulum ve Güncelleme

#### Seçenek 1: GitHub Klonundan Kurulum (Önerilen)
```bash
git clone https://github.com/SculptCode/omp-antigravity.git
cd omp-antigravity
python scripts/install_plugin.py
```
Bu komut eklentiyi `~/.gemini/config/plugins/omp-antigravity` (Windows'ta `%USERPROFILE%\.gemini\config\plugins\omp-antigravity`) dizinine kurar ve tüm JSON dosyalarını doğrular.

#### Seçenek 2: GitHub Releases Arşivinden Kurulum
`omp-antigravity-v<sürüm>.zip` dosyasını indirip açın ve çalıştırın:
```bash
python omp-antigravity/scripts/install_plugin.py
```

#### Güncelleme ve Paketleme
- Güncellemek için `python scripts/install_plugin.py` komutunu tekrar çalıştırın (Windows'ta çalışan MCP sunucu kilidine takılmadan yerinde günceller). MCP sunucu kodunu değiştirdiyseniz Antigravity **MCP Servers** ayarlarından `omp-antigravity_omp-memory` sunucusunu yeniden başlatın.
- Kendi sürüm arşivinizi oluşturmak için `python scripts/package_release.py` komutunu çalıştırabilirsiniz (`dist/` altına `.zip` ve `.sha256` üretir).

### Test ve Platform Sınırları
- Tüm testleri çalıştırmak için:
  ```bash
  python -m unittest discover -s tests -v
  ```
- Orijinal OMP'deki mesaj dizisini tur ortasında budama (`pruneToolOutputs`), bitmap bağlam sıkıştırma (`snapcompact`), `ovnfs` dosya sistemi ve arka plan LLM bellek daemon'u gibi Antigravity eklenti API'sinin desteklemediği özellikler ile bunların alternatifleri [Compatibility Matrix](references/compatibility-matrix.md) dosyasında ayrıntılı olarak belgelenmiştir.

---

## License

MIT License — see [LICENSE](LICENSE). Includes attribution to [can1357/oh-my-pi](https://github.com/can1357/oh-my-pi) (MIT).

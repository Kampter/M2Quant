# Changelog

All notable changes to M2Quant will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.2.0] - 2026-01-22

### Added
- npm package distribution via `@m2quant/claude-skill`
- Auto-installation script (`bin/install.js`) for Claude Code, Cursor, Codex agents
- Cross-platform skill installation support

### Fixed
- Fixed npm bin path configuration (removed invalid `./` prefix)

### Changed
- Skills are now installable via `npm install @m2quant/claude-skill`

## [1.1.0] - 2026-01-22

### Added
- YAML frontmatter to all skills for proper tool restrictions and invocation control
- `disable-model-invocation: true` to main m2quant skill to prevent auto-triggering
- `user-invocable: false` to internal skills (fetch-liquidity, fetch-prices, etc.)
- `context: fork` to data fetching skills for context isolation
- New `skills/m2quant/reference.md` with detailed methodology documentation
- New `skills/m2quant/examples/sample-report.md` with example output format
- New `scripts/run_analysis.py` standalone runner with dynamic path resolution
- Skill usage guide section in `.claude/CLAUDE.md`

### Changed
- Simplified all SKILL.md files to reduce context usage
- Replaced hardcoded absolute paths with dynamic `$PWD` resolution
- Moved detailed methodology from SKILL.md to reference.md for lazy loading
- Improved modularity with supporting files pattern

### Fixed
- `run_liquidity_only()` now passes empty DataFrame instead of None
- `run_signals_only()` now uses correct `generate_recommendations()` method

### Technical Details
- Skills now follow Claude Code official best practices
- Average SKILL.md size reduced by ~50% (576 deletions, 562 insertions)
- All skills properly declare `allowed-tools` for security

## [1.0.0] - 2026-01-22

### Added
- Initial release of M2Quant Global Liquidity Analysis System
- Core Python modules:
  - `data_fetcher.py` - FRED and Yahoo Finance data retrieval
  - `factor_engine.py` - Quantitative factor calculations
  - `signal_generator.py` - Trading signal generation with quadrant matrix
  - `report_generator.py` - Professional report formatting
- Claude Code Skills:
  - `/m2quant` - Main orchestration skill
  - `fetch-liquidity` - FRED data fetching
  - `fetch-prices` - Yahoo Finance price fetching
  - `calculate-factors` - Factor computation
  - `generate-signals` - Signal generation
  - `generate-report` - Report generation
- Configuration system with `config/thresholds.json` and `config/api_keys.json`
- Data caching to `data/` directory
- Report saving to `reports/` directory

### Features
- Net Liquidity calculation: `WALCL - TGA - RRP`
- Scissors Factor: `Liquidity_YoY% - Asset_YoY%`
- Z-score normalization with 60-day rolling window
- Four-state liquidity regime classification
- Weighted signal composition (Regime 50%, Threshold 30%, Momentum 20%)
- Confidence and position sizing calculations

[1.2.0]: https://github.com/Kampter/M2Quant/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/Kampter/M2Quant/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/Kampter/M2Quant/releases/tag/v1.0.0

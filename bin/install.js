#!/usr/bin/env node

const fs = require('fs');
const path = require('path');
const os = require('os');

const PACKAGE_NAME = 'm2quant';
const SKILLS_SOURCE = path.join(__dirname, '..', 'skills');

// Supported agent skill directories
const AGENT_PATHS = [
  { name: 'Claude Code', path: '.claude/skills' },
  { name: 'Cursor', path: '.cursor/skills' },
  { name: 'Codex', path: '.codex/skills' },
];

function copyDirRecursive(src, dest) {
  if (!fs.existsSync(dest)) {
    fs.mkdirSync(dest, { recursive: true });
  }

  const entries = fs.readdirSync(src, { withFileTypes: true });

  for (const entry of entries) {
    const srcPath = path.join(src, entry.name);
    const destPath = path.join(dest, entry.name);

    if (entry.isDirectory()) {
      copyDirRecursive(srcPath, destPath);
    } else {
      fs.copyFileSync(srcPath, destPath);
    }
  }
}

function removeDirRecursive(dir) {
  if (fs.existsSync(dir)) {
    fs.rmSync(dir, { recursive: true, force: true });
  }
}

function install() {
  console.log(`\n📦 Installing ${PACKAGE_NAME} skills...\n`);

  let installed = 0;

  for (const agent of AGENT_PATHS) {
    // Try both global and project-local paths
    const paths = [
      path.join(os.homedir(), agent.path),
      path.join(process.cwd(), agent.path)
    ];

    for (const basePath of paths) {
      const parentDir = path.dirname(basePath);

      // Only install if agent directory exists (agent is configured)
      if (fs.existsSync(parentDir)) {
        const destPath = path.join(basePath, PACKAGE_NAME);

        try {
          // Create skills directory if it doesn't exist
          if (!fs.existsSync(basePath)) {
            fs.mkdirSync(basePath, { recursive: true });
          }

          // Copy main skill only (m2quant)
          const mainSkillSrc = path.join(SKILLS_SOURCE, 'm2quant');
          if (fs.existsSync(mainSkillSrc)) {
            copyDirRecursive(mainSkillSrc, destPath);
            console.log(`  ✓ Installed to ${destPath}`);
            installed++;
          }
        } catch (err) {
          console.error(`  ✗ Failed to install to ${destPath}: ${err.message}`);
        }
      }
    }
  }

  if (installed > 0) {
    console.log(`\n✅ Successfully installed ${PACKAGE_NAME} to ${installed} location(s)`);
    console.log('\n📖 Usage: Run /m2quant in Claude Code for liquidity analysis\n');
  } else {
    console.log('\n⚠️  No supported AI agents found. Manual installation:');
    console.log('   Copy skills/m2quant/ to ~/.claude/skills/m2quant/\n');
  }
}

function uninstall() {
  console.log(`\n🗑️  Uninstalling ${PACKAGE_NAME} skills...\n`);

  let removed = 0;

  for (const agent of AGENT_PATHS) {
    const paths = [
      path.join(os.homedir(), agent.path, PACKAGE_NAME),
      path.join(process.cwd(), agent.path, PACKAGE_NAME)
    ];

    for (const skillPath of paths) {
      if (fs.existsSync(skillPath)) {
        try {
          removeDirRecursive(skillPath);
          console.log(`  ✓ Removed ${skillPath}`);
          removed++;
        } catch (err) {
          console.error(`  ✗ Failed to remove ${skillPath}: ${err.message}`);
        }
      }
    }
  }

  if (removed > 0) {
    console.log('\n✅ Uninstall complete\n');
  } else {
    console.log('\n⚠️  No installed skills found to remove\n');
  }
}

function showHelp() {
  console.log(`
M2Quant Skills Installer

Usage: m2quant-skill [command]

Commands:
  install     Install skills to detected AI agents (default)
  uninstall   Remove installed skills
  help        Show this help message

Examples:
  npx @m2quant/claude-skill
  npx @m2quant/claude-skill install
  npx @m2quant/claude-skill uninstall
`);
}

// Main
const action = process.argv[2] || 'install';

switch (action) {
  case 'install':
    install();
    break;
  case 'uninstall':
    uninstall();
    break;
  case 'help':
  case '--help':
  case '-h':
    showHelp();
    break;
  default:
    console.error(`Unknown command: ${action}`);
    showHelp();
    process.exit(1);
}

"""Compile the production initializer and its fields without Apple framework dependencies."""
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / 'apple/ClashClient/Extension/Module/ModuleRewriteProgram.swift').read_text()
initializer = source.split('    private struct JQBuild {\n', 1)[1].split('        private enum Found {', 1)[0]
with tempfile.TemporaryDirectory() as folder:
    probe = Path(folder) / 'Probe.swift'
    probe.write_text('''struct ModuleProgramRoom {}
enum ModuleJQ { struct Program {} }
enum ModuleRewriteProgram {
    static func check(_ room: ModuleProgramRoom) { _ = JQBuild(room: room) }
    private struct JQBuild {
''' + initializer + '    }\n}\n')
    subprocess.run([sys.argv[1], '-swift-version', '5', '-typecheck', str(probe)], check=True)
print('JQBuild initializer accessible to its enclosing type')

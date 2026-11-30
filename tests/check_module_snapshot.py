"""Compile the production row mapping and exercise present/missing modules."""
import subprocess
import sys
import tempfile
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = (root / 'apple/ClashClient/Sources/ConfigUI/ModulePageSnapshotBuilder.swift').read_text()
rows = source.split('        let rows = facts.state.modules.map { record in\n', 1)[1].split('        let install = install(facts)', 1)[0]
with tempfile.TemporaryDirectory() as folder:
    probe = Path(folder) / 'Probe.swift'
    binary = Path(folder) / 'probe'
    probe.write_text('''struct ModuleIR {}
struct Record { let id: String }
struct State { let modules: [Record] }
struct Facts { let state: State; let modules: [String: ModuleIR] }
enum Builder {
    struct Counted { let published: String; let written: String }
    static func counted(_ facts: Facts, record: Record, ir: ModuleIR) -> Counted {
        Counted(published: record.id, written: "written")
    }
    static func row(_ record: Record, ir: String?, locale: String, decryption: Bool, written: String?) -> String {
        "\\(record.id):\\(ir ?? "nil"):\\(written ?? "nil")"
    }
    static func check(_ facts: Facts) -> [String] {
        let locale = "", decryption = false
        let rows = facts.state.modules.map { record in
''' + rows + '''        return rows
    }
}
let state = State(modules: [Record(id: "present"), Record(id: "missing")])
precondition(Builder.check(Facts(state: state, modules: ["present": ModuleIR()])) == ["present:present:written", "missing:nil:nil"])
''')
    subprocess.run([sys.argv[1], '-swift-version', '5', str(probe), '-o', str(binary)], check=True)
    subprocess.run([str(binary)], check=True)
print('Module snapshot mapping passed for present and missing modules')

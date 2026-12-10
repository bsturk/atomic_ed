"""Apply/reverse/audit D-Day patches with binary fingerprint checks."""
import argparse
import json
from pathlib import Path

from .audit import audit_executable, format_audit_report
from .layers import apply_patch_set, COMPONENTS


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('executable', type=Path)
    parser.add_argument('-o', '--output', type=Path, help='Default: patch in place with a .bak backup')
    parser.add_argument('--reverse', action='store_true')
    parser.add_argument('--audit', action='store_true', help='Audit the executable against original and patch manifests')
    parser.add_argument('--json', action='store_true', help='Emit JSON output with --audit')
    parser.add_argument('--component', choices=COMPONENTS, default='engine',
                        help='engine (default); code-space; scenario-library; presentation; custom-artwork; advanced-orders; support-artwork; game-profiles; terrain-rules; nested-events; startup-selection; music; air-weather; library (all layers above engine); all')
    args = parser.parse_args()
    original = args.executable.read_bytes()
    if args.audit:
        report = audit_executable(original)
        print(json.dumps(report, indent=2) if args.json else format_audit_report(report))
        return
    try:
        data = apply_patch_set(original, args.component, reverse=args.reverse)
    except ValueError as error:
        parser.error(str(error))
    target = args.output or args.executable
    if target.resolve() == args.executable.resolve() and data != original:
        backup = target.with_name(target.name + '.bak')
        if backup.exists() and backup.read_bytes() not in (original, data):
            parser.error(f'Backup already exists with different content: {backup}')
        if not backup.exists():
            backup.write_bytes(original)
    elif target.exists() and target.read_bytes() != data:
        parser.error(f'Output already exists: {target}')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    print(f'{"Restored" if args.reverse else "Patched"}: {target}')

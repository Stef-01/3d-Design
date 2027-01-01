#!/opt/3d/blender-venv/bin/python
"""Minimal headless `blender` CLI built on the bpy PyPI module (Blender as a Python module).
Supports the flags the 3D skills use: -b/--background, --factory-startup, <file.blend>,
--python-exit-code N, --python-expr EXPR, -P/--python SCRIPT, --version, and `--` script args.
No GUI, no viewport; rendering works with Eevee/Cycles CPU as bpy allows."""
import runpy, sys, traceback

argv = sys.argv[1:]
if argv and argv[0] in ("--version", "-v"):
    import bpy
    print(f"Blender {bpy.app.version_string}"); sys.exit(0)

pre, post = (argv[:argv.index("--")], argv[argv.index("--"):]) if "--" in argv else (argv, [])
exit_code, actions, i = 0, [], 0
while i < len(pre):
    a = pre[i]
    if a in ("-b", "--background", "--enable-autoexec", "-noaudio", "--log-level"):
        if a == "--log-level": i += 1
    elif a == "--factory-startup": actions.append(("factory", None))
    elif a == "--python-exit-code": exit_code = int(pre[i + 1]); i += 1
    elif a in ("--python-expr",): actions.append(("expr", pre[i + 1])); i += 1
    elif a in ("-P", "--python"): actions.append(("script", pre[i + 1])); i += 1
    elif a.endswith(".blend"): actions.append(("open", a))
    else: print(f"blender_shim: ignoring unsupported flag {a}", file=sys.stderr)
    i += 1

import bpy
sys.argv = ["blender"] + pre + post   # scripts read args after "--"
try:
    for kind, val in actions:
        if kind == "factory": bpy.ops.wm.read_factory_settings(use_empty=False)
        elif kind == "open": bpy.ops.wm.open_mainfile(filepath=val)
        elif kind == "expr": exec(compile(val, "<python-expr>", "exec"), {"__name__": "__main__"})
        elif kind == "script": runpy.run_path(val, run_name="__main__")
except SystemExit as e:
    sys.exit(e.code)
except Exception:
    traceback.print_exc()
    sys.exit(exit_code or 1)

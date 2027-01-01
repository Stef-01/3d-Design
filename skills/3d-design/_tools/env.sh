# source this once per shell: every skill in this folder then finds its tools
#   source /mnt/project-files/skills/3d-design/_tools/env.sh
[ -d "${P:-}/venv" ] || P=/opt/3d      # a P left over from something else would lose every tool
export P SK="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)" PYTHONDONTWRITEBYTECODE=1
export PATH="$P/bin:$P/venv/bin:$HOME/.local/bin:$PATH" OPENSCADPATH="$P/openscad-libs:$SK/openscad__andreahaku/templates"
export BAMBU_STUDIO_CLI="$P/bin/bambu-studio" BAMBU_STUDIO_BIN="$P/bin/bambu-studio" BAMBU_STUDIO_PROFILES="$P/slicers/bambu/squashfs-root/resources/profiles" BAMBU_PROFILES_ROOT="$P/slicers/bambu/squashfs-root/resources/profiles/BBL"
bl() { python "$SK/blender-skills__EL4CTEO/blender-core/scripts/run_in_blender.py" "$@"; }       # the seven Blender skills: bl --blend F.blend --tool qa_check -- --objects NAME

"""Runs the build123d-mcp server's checks from the shell, for its three skills (b123d-modeling, b123d-edit, b123d-repair).
  b123d.py check PART.step|.stl|.py [330x320x325]      modeling: validate, measure, holes, printability (exact, from the real surfaces)
  b123d.py diff OLD.step NEW.step                      edit: what really changed between two revisions
  b123d.py holes PART.stl                              edit: screw holes in somebody else's mesh
  b123d.py repair PART.step                            repair: the validity gate, then its advice when it fails
  b123d.py call TOOL '{"json":"args"}' [PART]          any of its 47 tools"""
import asyncio, json, os, sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
async def main(a):
    async with stdio_client(StdioServerParameters(command=os.environ.get('B123D', '/opt/3d/venv/bin/build123d-mcp'), args=[], cwd=os.getcwd()), errlog=open(os.devnull, 'w')) as (r, w):
        async with ClientSession(r, w) as s:
            await s.initialize()
            async def c(n, show=True, **k):
                q = await s.call_tool(n, k); t = '\n'.join(getattr(x, 'text', None) or f'[{x.type}]' for x in q.content)
                if show: print(f'== {n}\n{t[:2500]}')
                return t
            async def load(f, n='part'):
                f = os.path.abspath(f); await (c('execute_file', path=f) if f.endswith('.py') else c('import_cad_file', path=f, name=n))
            k = a[0]
            if k == 'check': await load(a[1]); await c('validate'); await c('measure'); await c('analyze_printability', build_volume=(a[2] if len(a) > 2 else '330x320x325').replace('x', ' ')); await c('mesh_holes' if a[1].endswith('.stl') else 'find_holes')
            elif k == 'diff': await c('diff_step', old=os.path.abspath(a[1]), new=os.path.abspath(a[2]))
            elif k == 'holes': await load(a[1]); await c('mesh_holes')
            elif k == 'repair':
                await load(a[1]); t = await c('validate')
                if 'FAIL' in t: await c('locate_gate_defects', object_name='part'); await c('repair_advice', error_text=t[:1500], goal='pass the export gate')
            elif k == 'call':
                if len(a) > 3: await load(a[3])
                await c(a[1], **json.loads(a[2] if len(a) > 2 else '{}'))
if __name__ == '__main__':
    if len(sys.argv) < 3: sys.exit(__doc__)
    asyncio.run(main(sys.argv[1:]))

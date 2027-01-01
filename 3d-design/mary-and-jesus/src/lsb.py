import sys,trimesh; m=trimesh.load(sys.argv[1]); m=m.to_geometry() if hasattr(m,'to_geometry') else m; m.export('/tmp/w/t_%s.stl'%sys.argv[2]); print(m.bounds.round(1).tolist())

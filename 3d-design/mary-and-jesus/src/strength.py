import subprocess
a=subprocess.run(['/opt/3d/venv/bin/python','str.py'],capture_output=True,text=True).stdout; b=subprocess.run(['/opt/3d/venv/bin/python','whole.py'],capture_output=True,text=True).stdout
open('/tmp/w/strength_where_held.txt','w').write("Strength of each part where it is really held (worked out Dec 27, nothing printed)\nSame beam sum as line 4 of the checklist. PLA limit 14 MPa across layers, 39 MPa along them. sf = margin, target 2. 'at' = mm from the low end.\nHands and feet: 3 N at the fingertips or toes, held at the peg.\n"+a+b)

"""collect real slices into a table, and write the README"""
import re,glob,os,json
R={}
for f in sorted(glob.glob('/tmp/w/sl/*_*.txt')):
    t=open(f).read(); m=re.search(r'([\d.]+) h\s+(\d+) g\s+colour changes (\d+)',t); w=re.search(r'warning: (.*)',t)
    if m: R[os.path.basename(f)[:-4]]=(float(m[1]),int(m[2]),int(m[3]),w[1] if w else '?')
for k,v in R.items(): print(k,v)
main=[k for k in R if re.match(r'^(10|[1-9])_',k) and k!='5_scarf_leaves']; print('TOTAL without test',round(sum(R[k][0] for k in main),1),'h',sum(R[k][1] for k in main),'g',main)
json.dump(R,open('/tmp/w/slices.json','w'))

import re
path='/home/ahmex/Downloads/main.20ae4b101bd2326b5385.js'
text=open(path,'r',encoding='utf-8',errors='ignore').read()
patterns = [
    re.compile(r'http\.(get|post|put|delete|patch)\(([^\n;]{0,400})'),
    re.compile(r'\.(get|post|put|delete|patch)\(([^\n;]{0,400})')
]
seen=0
for rgx in patterns:
    for m in rgx.finditer(text):
        frag=m.group(0)
        if '/public/' in frag or '/api/' in frag or 'fishbowlapp.com/v4' in frag or 'rtu.fishbowlapp.com' in frag:
            print('MATCH:', frag[:600])
            print('---')
            seen += 1
            if seen >= 200:
                raise SystemExit

import sys; import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from minimize import minimize
ID=[0x0,0x1,0x3,0x6,0xF,0x0,0x5,0x0]
SEG={0:'1111110',1:'0110000',2:'1101101',3:'1111001',4:'0110011',5:'1011011',6:'1011111',7:'1110000',8:'1111111',9:'1111011',0xA:'1110111',0xB:'0011111',0xC:'1001110',0xD:'0111101',0xE:'1001111',0xF:'1000111'}
print("== digit bits from index (A=Q2,B=Q1,C=Q0)")
for bit in [3,2,1,0]:
    on=[i for i in range(8) if ID[i]>>bit&1]
    print('D%d ='%bit, minimize(on,[],3,'ABC')[0], ' m',on)
print("== segments direct from index")
for s,nm in enumerate('abcdefg'):
    on=[i for i in range(8) if SEG[ID[i]][s]=='1']
    print(nm,'=',minimize(on,[],3,'ABC')[0],' m',on)
print("== segments from hex digit D3..D0, full 16 hex")
for s,nm in enumerate('abcdefg'):
    on=[v for v in range(16) if SEG[v][s]=='1']
    print(nm,'=',minimize(on,[],4,['D3','D2','D1','D0'])[0])
print("== segments from hex digit, unused digits as don't care")
used=sorted(set(ID)); dc=[v for v in range(16) if v not in used]
for s,nm in enumerate('abcdefg'):
    on=[v for v in used if SEG[v][s]=='1']
    print(nm,'=',minimize(on,dc,4,['D3','D2','D1','D0'])[0])

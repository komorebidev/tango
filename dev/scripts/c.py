def L(h):
    h=h.lstrip('#'); r,g,b=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    f=lambda c: c/12.92 if c<=0.03928 else ((c+0.055)/1.055)**2.4
    return 0.2126*f(r)+0.7152*f(g)+0.0722*f(b)
def C(a,b):
    a,b=L(a),L(b); return round((max(a,b)+.05)/(min(a,b)+.05),2)
pairs=[('#1F1A1C','#FFF5F5'),('#6B5A5E','#FFF5F5'),('#6B5A5E','#FFFFFF'),('#6B5A5E','#FBECEF'),('#A84D5B','#FFF5F5'),('#A84D5B','#FBECEF'),('#FFFFFF','#A84D5B'),('#FFFFFF','#C87985'),('#1F1A1C','#C87985'),
('#1F1A1C','#D9B8F5'),('#1F1A1C','#DDF26B'),('#FFFFFF','#3D4FD1'),('#1F1A1C','#F0603A'),('#FFFFFF','#F0603A'),('#FFFFFF','#1F1A1C'),('#1F1A1C','#F2DDE0'),('#C87985','#FFF5F5'),
('#F6EEF0','#161214'),('#B8A8AC','#161214'),('#B8A8AC','#221C1F'),('#E8A3AF','#161214'),('#E8A3AF','#221C1F'),('#1F1A1C','#E8A3AF'),('#161214','#F6EEF0'),('#F6EEF0','#3E2A30'),('#B8A8AC','#2B2326'),('#E8A3AF','#2B2326'),('#C87985','#161214'),('#8C7479','#FFFFFF'),('#B8A8AC','#3E2A30')]
for a,b in pairs: print(a,b,C(a,b))

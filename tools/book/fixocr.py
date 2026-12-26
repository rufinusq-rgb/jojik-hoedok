def fix(P):
    """359쪽: OCR이 두 줄을 한 높이로 읽은 것 바로잡기"""
    if P['lab']!=359: return P
    for l in P['L']:
        if abs(l['b'][1]-373.8)<.5:
            if l['t'].startswith('1) 전통적') or l['t']=='~': l['b'][1],l['b'][3]=371.3,377.7
            else: l['b'][1],l['b'][3]=384.3,390.7
            l['b'][2]=max(c[2] for c in l['F'])
    return P

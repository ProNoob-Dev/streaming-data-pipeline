"""Generate docs/flow.svg: animated fraud-check flow for the README."""
stages=[("Payments topic","647 events in"),("Validate","2 broken out"),("Dedup","18 repeats out"),("Watermark","12 late out"),("Risk score","amount speed city device"),("Decision","allow review block")]
W,H,bw,gap,x0,y=1200,190,168,24,24,55
p=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Segoe UI,system-ui,sans-serif">',f'<rect width="{W}" height="{H}" rx="14" fill="#0b100e"/>','<text x="24" y="34" fill="#e9f2ed" font-size="19" font-weight="700">Every payment checked as it arrives</text>']
for i,(name,sub) in enumerate(stages):
    x=x0+i*(bw+gap)
    p.append(f'<rect x="{x}" y="{y}" width="{bw}" height="76" rx="8" fill="#131c18" stroke="#2dd4bf" stroke-width="1.5"/>')
    p.append(f'<text x="{x+bw/2}" y="{y+32}" fill="#e9f2ed" font-size="15" font-weight="700" text-anchor="middle">{name}</text>')
    p.append(f'<text x="{x+bw/2}" y="{y+54}" fill="#9db8aa" font-size="12" text-anchor="middle">{sub}</text>')
    if i<len(stages)-1:
        x2=x+bw
        p.append(f'<line x1="{x2+2}" y1="{y+38}" x2="{x2+gap-2}" y2="{y+38}" stroke="#2dd4bf" stroke-width="2"/>')
        p.append(f'<circle r="4" fill="#f59e0b"><animate attributeName="cx" values="{x2+2};{x2+gap-2}" dur="1.1s" begin="{i*0.18}s" repeatCount="indefinite"/><animate attributeName="cy" values="{y+38};{y+38}" dur="1.1s" repeatCount="indefinite"/></circle>')
p.append('<text x="24" y="168" fill="#9db8aa" font-size="13">605 allowed, 8 sent to review, 2 blocked. Rs 1,49,000 stopped on the spot.</text></svg>')
open("docs/flow.svg","w").write("\n".join(p));print("flow.svg written")

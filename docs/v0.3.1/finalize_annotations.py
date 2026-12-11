"""Apply final review annotations without changing copper or project rules."""
from pathlib import Path
import re
import pcbnew as p
from sexpr import children, prop
root=Path(__file__).resolve().parents[2]
project=root/'smart_motor_controller.kicad_pro'
original=project.read_bytes()
b=p.LoadBoard(str(root/'smart_motor_controller.kicad_pcb'))
def pos(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
for ref,x,y,angle in [('R105',133.8,67.7,90),('R106',133.8,75,90),('R108',137.8,67.9,0)]:
    t=b.FindFootprintByReference(ref).Reference();t.SetPosition(pos(x,y));t.SetTextAngle(p.EDA_ANGLE(angle,p.DEGREES_T))
for t in b.GetDrawings():
    if isinstance(t,p.PCB_TEXT):
        if t.GetText()=='USB':t.SetText('USB-C');t.SetPosition(pos(126.5,63.8));t.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
        if t.GetText()=='VUSB':t.SetPosition(pos(137.5,62.5));t.SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
p.SaveBoard(str(root/'smart_motor_controller.kicad_pcb'),b)
project.write_bytes(original)
for path in root.glob('*.kicad_sch'):
    s=path.read_text(encoding='utf-8')
    for block in children(s,'title_block'):
        new=re.sub(r'\(rev "[^"]*"\)', '(rev "0.3.1")',block)
        new=re.sub(r'\(date "[^"]*"\)', '(date "2026-09-09")',new)
        if path.name=='usb.kicad_sch':new=new.replace('(title "Encoders")','(title "USB-C and VBUS sensing")')
        s=s.replace(block,new)
    if path.name=='smart_motor_controller.kicad_sch':
        for block in children(s,'symbol'):
            if prop(block,'Reference')=='R109':
                new=block.replace('(at 184.15 86.36 90)','(at 184.15 88.265 0)').replace('(at 179.07 87.63 90)','(at 184.15 90.17 0)')
                s=s.replace(block,new)
    path.write_text(s,encoding='utf-8')

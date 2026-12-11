"""One-time v0.3.1 schematic migration; run against the original v0.3 baseline."""
from pathlib import Path
import re, uuid, shutil
from sexpr import *
root=Path(__file__).resolve().parents[2]
v4=root.parent/'kinisi-motor-controller-board-v4'
def uid():return str(uuid.uuid4())
def shift(s,dx,dy):
    return re.sub(r'\((at|xy) ([\d.-]+) ([\d.-]+)',lambda m:f'({m[1]} {float(m[2])+dx:g} {float(m[3])+dy:g}',s)
def label(name,x,y,angle=0):
    return f'(global_label "{name}" (shape input) (at {x} {y} {angle}) (effects (font (size 1.27 1.27)) (justify {"left" if angle==0 else "right"})) (uuid "{uid()}"))'
s=(root/'smart_motor_controller.kicad_sch').read_text()
assert 'USB_B_Micro' in s
rootuuid=re.search(r'"(.*?)"',children(s,'uuid')[0])[1]
# Replace the original USB region by a dedicated sheet copied from the validated V4 circuit.
remove=[]
for a,z,b in blocks(s):
    typ=b.split()[0][1:]
    if typ in ('symbol','global_label','no_connect','junction','text'):
        x,y=xy(b)
        if 210<x<270 and 60<y<135:remove.append((a,z))
    elif typ=='wire':
        points=[tuple(map(float,m)) for m in re.findall(r'\(xy ([\d.-]+) ([\d.-]+)\)',b)]
        if all(210<x<270 and 60<y<135 for x,y in points):remove.append((a,z))
for a,z in reversed(remove):s=s[:a]+s[z:]
sheetuid=uid()
sheet=children(s,'sheet')[0]
sheet=shift(sheet,20.32,-66.04).replace('power.kicad_sch','usb.kicad_sch').replace('"power"','"USB-C / VBUS sense"').replace('00000000-0000-0000-0000-0000608f63ea',sheetuid).replace('(page "2")','(page "4")')
s=s.rstrip()[:-1]+sheet+'\n)\n'
usb=(v4/'usb.kicad_sch').read_text()
refmap={'J501':'J10','U501':'U3','TP501':'TP2','R501':'R105','R502':'R106','R503':'R103','R504':'R104','R505':'R107','R506':'R108'}
usb=usb.replace('80812af8-15b5-4869-9083-c18d34e404b7',sheetuid)
for old,new in refmap.items():usb=usb.replace('"'+old+'"','"'+new+'"')
usb=usb.replace('"v0.4"','"v0.3.1"')
(root/'usb.kicad_sch').write_text(usb)
shutil.copyfile(v4/'Kinisi_Validated.kicad_sym',root/'Kinisi_Validated.kicad_sym')
tbl=(root/'sym-lib-table').read_text().rstrip()
if 'Kinisi_Validated' not in tbl: tbl=tbl[:-1]+'  (lib (name "Kinisi_Validated")(type "KiCad")(uri "${KIPRJMOD}/Kinisi_Validated.kicad_sym")(options "")(descr "Validated USB symbols copied from V4"))\n)\n'
(root/'sym-lib-table').write_text(tbl)
# Move the motor label one row down, dedicate PA9 to USB sense.
old=next(b for b in children(s,'global_label') if b.startswith('(global_label "M3_OUT2"'))
s=s.replace(old,shift(old,0,2.54)+'\n'+label('USB_SENSE',73.66,121.92))
for b in children(s,'no_connect'):
    if xy(b) in [(73.66,124.46),(73.66,147.32)]: s=s.replace(b,'')
# PB2 is row 147.32 of the MCU's right hand port-B bank. Check symbol below before use.
lib=children(s,'lib_symbols')[0]
mcu=next(b for b in children(lib,'symbol') if 'STM32F405' in b.splitlines()[0])
pin28=next(b for part in children(mcu,'symbol') for b in children(part,'pin') if re.search(r'\(number "28"',b))
px,py=xy(pin28); target=(55.88+px,139.7-py)
assert abs(target[0]-73.66)<.001 and abs(target[1]-147.32)<.001,target
s=s.rstrip()[:-1]+label('BOOT1',73.66,147.32)+'\n)\n'
r=next(b for b in children(s,'symbol') if prop(b,'Reference')=='R101')
r=shift(r,22.86,0).replace('"R101"','"R109"')
r=re.sub(r'\(uuid "[^"]+"\)',lambda m:f'(uuid "{uid()}")',r)
# R101 is rotated 180: resistor pin1 bottom; pin2 top. Labels connect the same way.
s=s.rstrip()[:-1]+r+'\n'+label('BOOT1',181.61,86.36)+'\n'+label('GND',181.61,91.44)+'\n)\n'
(root/'smart_motor_controller.kicad_sch').write_text(s)
# Four exact V4 bulk capacitor choices, keeping reference identities and polarity.
path=root/'brushed_motors_and_encoders.kicad_sch';s=path.read_text()
v4s=(v4/path.name).read_text();cap=next(b for b in children(v4s,'symbol') if prop(b,'Reference')=='C323')
fields=[b for b in children(cap,'property') if prop('('+b+')','LCSC Part #') or b.startswith('(property "Part Evaluation"')]
for b in children(s,'symbol'):
    if prop(b,'Reference') in ('C302','C304','C306','C308'):
        new=b.replace('Capacitor_THT:CP_Radial_D5.0mm_P2.00mm','Capacitor_SMD:CP_Elec_5x5.4')
        for field in fields:
            dx,dy=xy(b);cx,cy=xy(cap);new=new[:-1]+shift(field,dx-cx,dy-cy)+'\n)'
        s=s.replace(b,new)
path.write_text(s)
print('Schematic migration complete; USB sheet UUID',sheetuid)

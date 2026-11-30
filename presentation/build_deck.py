from pathlib import Path
from xml.sax.saxutils import escape as E
import zipfile, hashlib, subprocess, math
P=Path(__file__).resolve().parent
A=P/'assets'
BG='101F29'; PANEL='192F3B'; TEAL='62D5BE'; WHITE='F4F3EB'; MUTED='B6C6CC'; GOLD='F4BE69'
slides=[]
def text(x,y,w,h,s,size=24,color=WHITE,bold=False,font='Aptos',link=None):
    paras=[]
    for line in s.split('\n'):
        r=f'<a:rPr lang="en-US" sz="{int(size*100)}" b="{int(bold)}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="{font}"/>'
        if link:
            rid='rId'+str(len(links)+10);links.append((rid,link));r+=f'<a:hlinkClick r:id="{rid}"/>'
        r+='</a:rPr>'
        paras.append(f'<a:p><a:pPr spaceAfter="900"/ ><a:r>{r}<a:t>{E(line)}</a:t></a:r></a:p>'.replace('spaceAfter="900"/ >','/ >').replace('/ >','/>'))
    return shape(x,y,w,h,'<p:txBody><a:bodyPr wrap="square" lIns="0" rIns="0" tIns="0" bIns="0"/><a:lstStyle/>'+''.join(paras)+'</p:txBody>')
def shape(x,y,w,h,body='',fill=None):
    global sid;sid+=1
    col=f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else '<a:noFill/>'
    return f'<p:sp><p:nvSpPr><p:cNvPr id="{sid}" name="Shape {sid}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{int(x*914400)}" y="{int(y*914400)}"/><a:ext cx="{int(w*914400)}" cy="{int(h*914400)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{col}<a:ln><a:noFill/></a:ln></p:spPr>{body}</p:sp>'
def image(x,y,w,h,path):
    global sid;sid+=1
    path=path.with_suffix('.png')
    rid='rId'+str(len(images)+100);images.append((rid,path))
    return f'<p:pic><p:nvPicPr><p:cNvPr id="{sid}" name="{path.name}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr><p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill><p:spPr><a:xfrm><a:off x="{int(x*914400)}" y="{int(y*914400)}"/><a:ext cx="{int(w*914400)}" cy="{int(h*914400)}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>'
def start(title,eyebrow):
    global sid,links,images,content
    sid=1;links=[];images=[]
    content=shape(0,0,13.333,7.5,fill=BG)+shape(.55,.55,.09,.3,fill=TEAL)
    content+=text(.8,.53,11,.35,eyebrow.upper(),12,TEAL,True)
    content+=text(.65,1.05,12.1,.8,title,34,WHITE,True)
def add(s):
    global content; content+=s
def finish(notes):
    add(shape(.65,7.04,12.0,.015,fill='36505C'))
    add(text(.65,7.15,10,.2,'A WALK THROUGH KOCHI  /  MILESTONE 4',10,MUTED))
    add(text(12.1,7.12,.7,.3,f'{len(slides)+1:02d} / 10',10,TEAL))
    slides.append((content,links[:],images[:],notes))
def card(x,y,w,h,title,body):
    return shape(x,y,w,h,fill=PANEL)+text(x+.25,y+.22,w-.5,.5,title,21,TEAL,True)+text(x+.25,y+.9,w-.5,h-1.05,body,22)
def svg(name,w,h,body):
    p=A/name;p.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>');return p
def st(x,y,s,size=23,c='#F4F3EB',anchor='middle'):
    return f'<text x="{x}" y="{y}" text-anchor="{anchor}" fill="{c}" font-family="Arial" font-size="{size}">{E(s)}</text>'
def box(x,y,w,h,s,c='#192F3B'):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{c}" stroke="#62D5BE" stroke-width="2"/>'+''.join(st(x+w/2,y+h/2+(i-(len(s.split('|'))-1)/2)*25+7,line,21) for i,line in enumerate(s.split('|')))
def arrow(points,label='',lx=0,ly=0):
    coords=[tuple(map(float,p.split(','))) for p in points.split()]
    (px,py),(x,y)=coords[-2:]; dx=x-px;dy=y-py;l=math.hypot(dx,dy);ux=dx/l;uy=dy/l
    tri=f'{x},{y} {x-11*ux+5*uy},{y-11*uy-5*ux} {x-11*ux-5*uy},{y-11*uy+5*ux}'
    return f'<polyline points="{points}" fill="none" stroke="#62D5BE" stroke-width="2.5"/><polygon points="{tri}" fill="#62D5BE"/>'+ (st(lx,ly,label,16,'#B6C6CC') if label else '')
def defs(): return '<defs><marker id="a" markerWidth="9" markerHeight="9" refX="8" refY="4" orient="auto"><path d="M0,0 L8,4 L0,8" fill="#62D5BE"/></marker></defs>'
# Actual output from the host-compiled game engine, rendered as terminal captures.
raw=(A/'game_output.txt').read_text(); screens=raw.split('------------------------------------------------------------\n')
for key,name in [('FORT KOCHI VILLAGE','village'),('THE CHINESE FISHING NETS','nets'),('ST. FRANCIS CHURCH','church')]:
    screen=next(s for s in screens if s.startswith(key)).split('\n>')[0].strip()
    lines=screen.splitlines()
    art=[]
    for line in lines[1:]:
        if not line.strip(): break
        art.append(line)
    body='<rect width="600" height="440" rx="16" fill="#0A141D"/><rect width="600" height="48" rx="16" fill="#28404C"/>'
    body+=st(24,31,'KOCHI / captured game output',18,'#B6C6CC','start')
    body+=st(24,90,lines[0],23,'#62D5BE','start')
    for i,line in enumerate(art):
        body+=f'<text x="24" y="{140+i*38}" fill="#DAEFE4" font-family="Menlo, monospace" font-size="30" xml:space="preserve">{E(line).replace(chr(32), "&#160;")}</text>'
    body+=st(24,405,'> look',25,'#B6C6CC','start')
    svg(name+'.svg',600,440,body)
flow=defs()
for x,y,w,h,s in [(25,30,220,80,'Initialize MCU|and serial console'),(315,30,220,80,'Receive bytes|in UART interrupt'),(605,30,220,80,'Queue and assemble|a command line'),(605,200,220,80,'Normalize input|and dispatch'),(315,200,220,80,'Update state|and inventory'),(25,200,220,80,'Render scene|and prompt')]: flow+=box(x,y,w,h,s)
flow+=arrow('245,70 315,70')+arrow('535,70 605,70')+arrow('715,110 715,200','Enter',755,160)+arrow('605,240 535,240')+arrow('315,240 245,240')+arrow('135,280 135,340 875,340 875,70 825,70','Repeat for each command',490,327)
svg('flow.svg',900,370,flow)
state=defs()
for x,y,w,h,s in [(20,35,130,60,'MENU'),(205,35,130,60,'MODE'),(385,35,175,60,'VILLAGE'),(385,150,175,60,'FISHERMAN'),(620,35,155,60,'NETS'),(835,35,165,60,'CHURCH'),(835,175,165,60,'SHRINE'),(835,315,165,60,'GUARDIAN'),(590,425,190,60,'HUNTER_END'),(825,425,195,60,'PROTECTOR_END'),(315,425,180,60,'GAME_OVER'),(20,425,130,60,'QUIT'),(30,235,230,65,'INVENTORY')]:state+=box(x,y,w,h,s)
state+=arrow('150,65 205,65','Start',178,47)+arrow('335,65 385,65','Normal',360,25)+arrow('472,95 472,150','talk / back',535,127)+arrow('560,65 620,65','explore',588,47)+arrow('775,65 835,65','key',806,47)+arrow('917,95 917,175','key required',996,140)+arrow('917,235 917,315','153 + key',990,280)+arrow('870,375 685,425','take',750,390)+arrow('950,375 950,425','protect',1001,401)+arrow('590,455 495,455')+arrow('925,485 925,520 405,520 405,485')+arrow('315,455 150,455','q',231,440)+arrow('405,425 405,350 295,350 295,120 85,120 85,95','r: reset',346,338)+arrow('270,95 270,225 800,225 800,205 835,205','Demo: key + clues',610,253)+arrow('85,35 85,12 5,12 5,455 20,455')
state+=st(390,270,'i → inventory',20,'#F4BE69')+st(410,300,'b → exact caller scene',20,'#B6C6CC')+st(451,560,'Simplified: help, look, invalid input, and most back links omitted.',17,'#B6C6CC')
svg('state.svg',1060,585,state)
start('A Walk Through Kochi','Milestone 4 • Presentation & live demo')
add(text(.68,2.05,8.2,1.1,'The Lost Treasure of\nKappiri Muthappan',31,TEAL,True))
add(text(.7,3.6,8,1,'A serial-terminal adventure built in C\nfor the NUCLEO-C071RB.',24))
add(text(.7,5.35,8,1,'Pettrus Konnnoth\nNovember 30, 2026',23,WHITE))
add(text(9,2.3,4,3,'      |\\\n  ____|_\\____\n  \\_________/\n ~~~~~~~~~~~~~',25,TEAL,font='Menlo'))
finish('35 seconds. Introduce yourself and the project: a fictional adventure inspired by Fort Kochi folklore, running as a C state machine over a serial terminal. The source reviewed for this presentation is C071_port, not the original L476 project. Transition: why build a text adventure on a microcontroller?')
start('A place to explore. A system to engineer.','02 / Overview')
add(card(.65,2,5.6,4.5,'PURPOSE & MOTIVATION','Explore a fictional Fort Kochi through\ntext, ASCII scenes, and discoveries.\n\nUse a familiar place to make embedded\nprogramming interactive and memorable.'))
add(card(6.5,2,6.18,4.5,'THREE OBJECTIVES','01  Guide players with readable scenes.\n\n02  Track choices, clues, and inventory.\n\n03  Handle terminal input reliably on\n       a small embedded target.'))
finish('40 seconds. Keep this overview free of ending spoilers. Describe the setting and the purpose, then the three objectives. The main engineering idea is making narrative interactions deterministic and testable while keeping the interface simple enough for a serial console.')
start('Live demo: from village to final choice','03 / Demonstration')
add(card(.65,2,5.5,3.85,'PLATFORM & CONTROLS','NUCLEO-C071RB → ST-LINK → terminal\n115200 baud • 8N1 • no flow control\n\nNumber + Enter: choose an action\ni / b: inventory / back\nlook / help: scene / controls'))
add(card(6.4,2,6.28,3.85,'WHAT I WILL SHOW','01  Start → Normal → village and nets\n02  Find key → church → read clue\n03  Inventory → wrong code → retry\n04  Final choice → ending → restart'))
add(text(.85,6.14,11.8,.65,'Fast backup route: Start → Demo → 153 → choose ending → Continue',20,GOLD))
finish('45 seconds to explain the demo plan; execute the live demo separately if the instructor allows. Open the serial terminal before resuming the board, disable local echo, enlarge the font, then RESET. Full route, Enter after each: 1, 1, 1, 1, 2, 1, 1, i, b, 3, 000, 153, 1, 1, r. This shows the fisherman, key, inscription, inventory, wrong-code recovery, and Treasure Hunter ending. From the menu use 1, 2, 153, 2, 1 for the alternate ending; q quits. Demo mode supplies the key and clues and is NOT a second difficulty. Hardware execution was not verified during deck creation. Before class check USB cable, COM port, projector font and reset; keep a 1–2 minute backup recording if possible. The current build cannot demonstrate every rubric feature; see slide 7.')
start('Three places, three ASCII identities','04 / Screenshots')
for x,name,title,cap in [(0.65,'village','01  Fort Kochi village','Roofs establish the starting area.'),(4.77,'nets','02  Chinese fishing nets','The search leads to a key pickup.'),(8.89,'church','03  St. Francis Church','The inscription guides the next step.')]:
    add(image(x,2.15,3.8,2.787,A/(name+'.svg')))
    add(text(x,5.0,3.8,.4,title,21,TEAL,True));add(text(x,5.6,3.8,.85,cap,19))
add(text(.65,6.62,12,.25,'Captured from the actual C game engine on the host; these are scene illustrations, not three inventory-item artworks.',12,MUTED))
finish('40 seconds. These captures come from executing Kochi_Init and Kochi_Command in the current C source. They reproduce actual game output and are not photographs of a flashed board. Point out roofs, the fishing-net rig, and the church façade. Distinct ASCII scenes give locations a visual identity. These meet the slide requirement for three ASCII examples, but should not be described as three collectible-item artworks for the live-demo rubric.')
start('One command at a time','05 / High-level flowchart')
add(image(.85,1.95,11.6,4.0,A/'flow.svg'))
add(text(.85,6.05,11.7,.7,'• UART interrupts collect bytes; the main loop processes complete commands.\n• Game logic updates progress and prints the next scene through an output callback.',20))
finish('45 seconds. Follow the arrows from hardware initialization to UART receive, the ring buffer and line assembly, command normalization, state/inventory changes, and text output. Enter triggers dispatch. The interrupt captures bytes; it does not run the narrative engine. Separating terminal handling from game logic lets the same engine run on the board and in host tests. Output is synchronous, so avoid claiming the entire system is non-blocking.')
start('States make the story predictable','06 / State machine')
add(image(.72,1.88,11.9,4.5,A/'state.svg'))
add(text(.85,6.47,12,.5,'• Key + correct code unlock the guardian.   • Inventory remembers and restores its caller.',19))
finish('45 seconds. This simplified diagram uses the enum names in kochi_game.c. MENU leads to MODE. Normal enters VILLAGE; Demo preloads the key and clues and jumps to SHRINE. Explore through NETS and CHURCH. The church-to-shrine gate requires the key; code 153 plus the key opens the guardian interaction. The two choices lead to distinct ending screens, then GAME_OVER. Restart clears session data. Inventory is a temporary state and b restores the stored caller. The full code also supports back links, invalid-command retries, help, look, and RESET after quit; these are omitted for legibility.')
start('What works—and what still needs work','07 / Discussion')
add(card(.65,2,5.85,4.68,'CURRENT LIMITATIONS','No saved-game Continue or character\nselection; progress lives only in RAM.\n\nNormal / Demo are not Easy / Hard.\n\nOne code lock; no player-marker map\nor three collectible ASCII item artworks.'))
add(card(6.75,2,5.93,4.68,'CHALLENGES → SOLUTIONS','Mixed terminal line endings\n→ CR / LF / CRLF handling + editing.\n\nInput overflow and UART faults\n→ bounded buffers + recovery prompt.\n\nInventory losing the current scene\n→ save and restore the caller state.'))
finish('55 seconds. Be specific and transparent. Several live-demo requirements are not yet implemented: saved-game Continue, character selection, two real difficulty levels, a map with player/item markers, three item artworks, and three independent puzzles. Searching for the key and reading the inscription are interactions, not two additional solved puzzles. The distinct locations and ending screens are present. Technical challenges are supported by code: line-ending normalization and backspace handling, bounded queue and line buffers with fault recovery, and a dedicated inventory_caller. During deck preparation, both existing host test suites passed under AddressSanitizer and UndefinedBehaviorSanitizer. These checks do not replace a board-and-projector rehearsal.')
start('Small hardware, clear interaction','08 / Conclusion')
add(card(.65,2,6.15,4.5,'KEY TAKEAWAYS','A state machine makes story paths\nexplicit and easy to test.\n\nASCII gives a serial interface identity.\n\nInput handling matters as much as\nthe narrative logic.'))
add(card(7.05,2,5.63,4.5,'FUTURE DIRECTIONS','Complete the gameplay rubric:\ncharacters, difficulty, item map,\nand two more puzzles.\n\nAdd persistent saves and a\nContinue option at the main menu.'))
finish('35 seconds. Recap three takeaways: deterministic story structure, expressive ASCII, and reliable command handling. Distinguish future work from existing capabilities. Prioritize the missing gameplay rubric features, then persistence. Do not suggest these features are already in the submitted build.')
start('Built with tools—and feedback','09 / Acknowledgments')
add(card(.65,2,5.85,4.4,'PEOPLE & INSPIRATION','Course instructor\nProject requirements and assessment.\n\nFort Kochi\nSetting and folklore inspiration for\na fictional story.'))
add(card(6.75,2,5.93,4.4,'TOOLS & LIBRARIES','STMicroelectronics\nSTM32CubeIDE, STM32 HAL, ST-LINK.\n\nArm CMSIS • C standard library\nClang + sanitizers for host validation.\nOpenAI Codex for deck preparation.'))
finish('20 seconds. Thank the instructor and acknowledge the toolchain. The story is fictional and inspired by the setting, not a historical account. Credit any additional collaborators verbally if applicable; none were supplied for this deck.')
start('Source, tools, and the demo snapshot','10 / Resources')
add(text(.85,2.05,11.5,.4,'PROJECT REPOSITORY — REPLACE BEFORE SUBMISSION',15,TEAL,True))
add(text(.85,2.6,11.7,.6,'https://github.com/USERNAME/REPOSITORY',25,WHITE,link='https://github.com/USERNAME/REPOSITORY'))
add(text(.85,3.38,11.5,.35,'GitHub URL placeholder • repository / branch not supplied',17,MUTED))
add(text(.85,4.15,10,.45,'STM32CubeIDE — official development tools',22,TEAL,link='https://www.st.com/en/development-tools/stm32cubeide.html'))
add(text(.85,4.9,10,.45,'Arm CMSIS — official source and documentation',22,TEAL,link='https://github.com/ARM-software/CMSIS_5'))
sha=hashlib.sha256((P.parent/'C071_port/kochi_game.c').read_bytes()).hexdigest()[:12]
add(shape(.65,5.8,12.03,.93,fill=PANEL));add(text(.85,6.02,11.6,.55,f'Version: C071_port snapshot • 2026-11-30 • source SHA-256: {sha}',19,WHITE))
finish('20 seconds. Replace the visible GitHub placeholder and its hyperlink with your real repository before submission. No Git repository or branch metadata exists in this workspace; the dated snapshot plus source-file SHA-256 identify the reviewed version without inventing a tag. Local reference: C071_port/PLAY.txt, kochi_game.c, uart_game.inc and tests. The slide-by-slide speaking budget totals 420 seconds (7 minutes). Shorten discussion by 20 seconds to target 6:40. Live gameplay may need additional time depending on instructor expectations.')
subprocess.run(['swift',str(P/'render_assets.swift')]+[str(p) for p in A.glob('*.svg')],check=True,env={**__import__('os').environ,'CLANG_MODULE_CACHE_PATH':'/private/tmp/kochi_swift_cache'})
# Write a minimal, standards-based PowerPoint package with native editable text.
NS='xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"'
def rels(items):return '<?xml version="1.0" encoding="UTF-8"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join(f'<Relationship Id="{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/{t}" Target="{E(v)}"'+(' TargetMode="External"' if t=='hyperlink' else '')+'/>' for i,t,v in items)+'</Relationships>'
def tree(s):return '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'+s+'</p:spTree>'
out=P/'Kochi_Milestone_4_Pettrus_Konnnoth.pptx'
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
    types={'presentation':'presentationml.presentation.main','slideMasters/slideMaster1':'presentationml.slideMaster','slideLayouts/slideLayout1':'presentationml.slideLayout','theme/theme1':'theme','notesMasters/notesMaster1':'presentationml.notesMaster'}
    for i in range(1,11):types[f'slides/slide{i}']='presentationml.slide';types[f'notesSlides/notesSlide{i}']='presentationml.notesSlide'
    ct='<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Default Extension="png" ContentType="image/png"/>'
    for part,t in types.items():ct+=f'<Override PartName="/ppt/{part}.xml" ContentType="application/vnd.openxmlformats-officedocument.{t}+xml"/>'
    z.writestr('[Content_Types].xml',ct+'</Types>');z.writestr('_rels/.rels',rels([('rId1','officeDocument','ppt/presentation.xml')]))
    z.writestr('ppt/presentation.xml',f'<p:presentation {NS}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst><p:sldIdLst>'+''.join(f'<p:sldId id="{255+i}" r:id="rId{i+2}"/>' for i in range(1,11))+'</p:sldIdLst><p:sldSz cx="12192000" cy="6858000" type="screen16x9"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
    z.writestr('ppt/_rels/presentation.xml.rels',rels([('rId1','slideMaster','slideMasters/slideMaster1.xml'),('rId2','notesMaster','notesMasters/notesMaster1.xml')]+[(f'rId{i+2}','slide',f'slides/slide{i}.xml') for i in range(1,11)]))
    cmap='<p:clrMap accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" bg1="lt1" bg2="lt2" folHlink="folHlink" hlink="hlink" tx1="dk1" tx2="dk2"/>'
    z.writestr('ppt/slideMasters/slideMaster1.xml',f'<p:sldMaster {NS}><p:cSld>{tree("")}</p:cSld>{cmap}<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst><p:txStyles/></p:sldMaster>')
    z.writestr('ppt/slideMasters/_rels/slideMaster1.xml.rels',rels([('rId1','slideLayout','../slideLayouts/slideLayout1.xml'),('rId2','theme','../theme/theme1.xml')]))
    z.writestr('ppt/slideLayouts/slideLayout1.xml',f'<p:sldLayout {NS} type="blank"><p:cSld name="Blank">{tree("")}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
    z.writestr('ppt/slideLayouts/_rels/slideLayout1.xml.rels',rels([('rId1','slideMaster','../slideMasters/slideMaster1.xml')]))
    colors={'dk1':BG,'lt1':WHITE,'dk2':PANEL,'lt2':MUTED,'accent1':TEAL,'accent2':GOLD,'accent3':'5BA9C4','accent4':'CB8989','accent5':'94AD83','accent6':'B7A0D9','hlink':TEAL,'folHlink':GOLD}
    z.writestr('ppt/theme/theme1.xml','<a:theme xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" name="Kochi"><a:themeElements><a:clrScheme name="Kochi">'+''.join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k,v in colors.items())+'</a:clrScheme><a:fontScheme name="Kochi"><a:majorFont><a:latin typeface="Aptos Display"/><a:ea typeface=""/><a:cs typeface=""/></a:majorFont><a:minorFont><a:latin typeface="Aptos"/><a:ea typeface=""/><a:cs typeface=""/></a:minorFont></a:fontScheme><a:fmtScheme name="Kochi"><a:fillStyleLst/><a:lnStyleLst/><a:effectStyleLst/><a:bgFillStyleLst/></a:fmtScheme></a:themeElements></a:theme>')
    z.writestr('ppt/notesMasters/notesMaster1.xml',f'<p:notesMaster {NS}><p:cSld>{tree("")}</p:cSld>{cmap}<p:notesStyle/></p:notesMaster>')
    z.writestr('ppt/notesMasters/_rels/notesMaster1.xml.rels',rels([('rId1','theme','../theme/theme1.xml')]))
    for i,(c,ls,ims,note) in enumerate(slides,1):
        z.writestr(f'ppt/slides/slide{i}.xml',f'<p:sld {NS}><p:cSld>{tree(c)}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')
        r=[('rId1','slideLayout','../slideLayouts/slideLayout1.xml'),('rId2','notesSlide',f'../notesSlides/notesSlide{i}.xml')]
        for rid,path in ims:r.append((rid,'image','../media/'+path.name))
        r += [(rid,'hyperlink',url) for rid,url in ls]
        z.writestr(f'ppt/slides/_rels/slide{i}.xml.rels',rels(r))
        body=f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes"/><p:cNvSpPr/><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:t>{E(note)}</a:t></a:r></a:p></p:txBody></p:sp>'
        z.writestr(f'ppt/notesSlides/notesSlide{i}.xml',f'<p:notes {NS}><p:cSld>{tree(body)}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')
        z.writestr(f'ppt/notesSlides/_rels/notesSlide{i}.xml.rels',rels([('rId1','notesMaster','../notesMasters/notesMaster1.xml'),('rId2','slide',f'../slides/slide{i}.xml')]))
    for p in A.glob('*.png'):z.write(p,'ppt/media/'+p.name)
print(out)

"""Builds site/html/: every research page laid out the way dieabdulhadi.com/theory explains things
(numbered sections that fade in as you scroll, a small tag, a line drawing beside each explanation with an
italic caption, formulas each with a one-line plain explanation). The look only: the words, numbers and
verdicts are this repository's own, unchanged. No sound anywhere. Run from the repo root:
    python3 tools/theory_site/build.py"""
import os, re, ast, glob, json, html, sys
import markdown
sys.path.insert(0, os.path.dirname(__file__)); import draw as D
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),'..','..'))
OUT=os.path.join(ROOT,'site','html'); os.makedirs(OUT,exist_ok=True)
GH='https://github.com/DIEAbdulHadi/Hadiya-Research/blob/main/'
E=html.escape
ROMAN=['I','II','III','IV','V','VI','VII','VIII','IX','X','XI','XII','XIII','XIV','XV','XVI','XVII','XVIII','XIX','XX','XXI','XXII','XXIII','XXIV','XXV','XXVI','XXVII','XXVIII','XXIX','XXX','XXXI','XXXII','XXXIII','XXXIV','XXXV','XXXVI','XXXVII','XXXVIII','XXXIX','XL']
MD=lambda s: markdown.markdown(s,extensions=['tables','fenced_code','sane_lists'])

# ---------------------------------------------------------------- page parts
def fig(svg,caption): return f'<figure class="draw">{svg}<figcaption>{E(caption)}</figcaption></figure>'
def note(formula,tag,text): return f'<div class="note"><p class="f">{formula}</p><p><span class="tag">{E(tag)}</span>{text}</p></div>'
def vclass(v):
    v=v.lower()
    for k in ('loss','win','tie','mixed'):
        if v.startswith(k): return k
    return ''
def part(i,tag,title,body,figs=(),notes=(),tagcls='',pid=None):
    f=''.join(fig(s,c) for s,c in figs); n=('<div class="notes">'+''.join(notes)+'</div>') if notes else ''
    idattr=f' id="{pid}"' if pid else ''
    return (f'<li><article class="part reveal"{idattr} aria-labelledby="h{i}"><p class="kicker">'
            f'<span class="tag {tagcls}">{E(tag)}</span></p><h2 id="h{i}">{E(title)}</h2>{body}{f}{n}</article></li>')
def tables_to_cards(h): return re.sub(r'(<table>.*?</table>)',r'<figure class="draw"><div class="tablewrap">\1</div></figure>',h,flags=re.S)
NAV=[('index.html','Research'),('problem-first.html','Problem first'),('results.html','Results'),('open-problems.html','Open problems'),('research.html','Studies'),('theories.html','Theories'),('documentaries.html','Documentaries'),('bugs.html','Bugs found'),('paper.html','Paper')]
def page(fn,title,lede,parts,define=None,hero_art=None,links=(),where=''):
    d=''
    if define: d=f'<dl class="define"><dt>{E(define[0])}<span class="pos">{E(define[1])}</span></dt><dd>{define[2]}</dd></dl>'
    art=f'<div class="art"><canvas id="field" aria-hidden="true"></canvas><p class="cap">{E(hero_art)}</p></div>' if hero_art else '<div></div>'
    nav=''.join(f'<a href="{h}">{E(n)}</a>' for h,n in NAV if h!=fn)
    lk=('<div class="links">'+''.join(f'<a href="{h}">{E(n)}</a>' for h,n in links)+'</div>') if links else ''
    doc=f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(title)} | DIEHadiya Research</title>
<meta name="description" content="{E(re.sub('<[^>]+>','',lede))[:155]}">
<meta name="theme-color" content="#060408">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400&family=IBM+Plex+Mono:wght@300;400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/theme.css"></head>
<body><a class="skip" href="#main">Skip to the words</a>
<header class="top"><a class="mark" href="index.html" aria-label="DIEHadiya Research, back to the beginning">DIE</a><span class="where">{E(where)}</span><nav aria-label="Pages">{nav}</nav></header>
<main id="main"><section class="hero" aria-labelledby="title"><div><h1 id="title">{E(title)}</h1><div class="lede">{lede}</div>{d}<p class="scroll">Scroll</p></div>{art}</section>
<ol class="parts">{''.join(parts)}</ol>{('<div style="padding:0 clamp(20px,5vw,64px) 60px">'+lk+'</div>') if lk else ''}</main>
<footer>DIEHadiya Research, by DIEAbdulHadi and Hadiya. Every number links to its proof in the repository.</footer>
<script src="assets/theme.js"></script></body></html>'''
    open(os.path.join(OUT,fn),'w').write(doc)

# ---------------------------------------------------------------- markdown documents -> parts
TAGRULES=[('in the papers','The problem'),('the problem','The problem'),('in short','In short'),('already known','Known science'),('known physics','Known physics'),('known','Known science'),
 ('how I solve','Her way'),('my theory','Her way'),('her way','Her way'),('my answer','Her way'),('theory','Her way'),('design','Her way'),('the test','The test'),('setup','The test'),('method','The test'),
 ('benchmark','Public benchmark'),('result','The result'),('numbers','The result'),('what it means','What it means'),('what this means','What it means'),('verdict','The verdict'),('novelty','New or known'),('new or known','New or known'),
 ('would change','What would prove it wrong'),('prove','What would prove it wrong'),('wrong','What would prove it wrong'),('limit','Honest limits'),('caveat','Honest limits'),('run it','Run it yourself'),('reproduc','Run it yourself'),('source','Sources'),('reference','Sources'),('next','Next steps'),('check','A further check'),('correction','A correction')]
def tag_for(head):
    h=head.lower()
    for k,v in TAGRULES:
        if k in h: return v
    return 'The work'
def fix_links(h,docpath):
    base=os.path.dirname(docpath)
    def rep(m):
        url=m.group(1)
        if re.match(r'(https?:|mailto:|#)',url): return m.group(0)
        p=os.path.normpath(os.path.join(base,url.split('#')[0])); return f'href="{GH}{os.path.relpath(os.path.join(ROOT,p),ROOT)}"'
    return re.sub(r'href="([^"]+)"',rep,h)
def read_doc(path):
    s=open(os.path.join(ROOT,path)).read()
    if s.startswith('---'): s=s.split('---',2)[2]
    m=re.search(r'^# (.+)$',s,re.M); title=m.group(1).strip() if m else os.path.basename(path)
    s=s[m.end():] if m else s
    chunks=re.split(r'^## ',s,flags=re.M); intro=chunks[0].strip(); secs=[]
    for c in chunks[1:]:
        head,_,body=c.partition('\n'); secs.append((head.strip(),body.strip()))
    return title,intro,secs
def clean_head(h): return re.sub(r'^\d+[a-z]?\.\s*','',re.sub(r'^(Known physics|My theory|Known physics and my theory)\s*:\s*','',h)).strip()
def plain(md_text,n=320):
    md_text=re.sub(r'^\s*(?:[-*]|\d+\.)\s+','',md_text,flags=re.M)
    t=re.sub(r'[*_`>#]|\[(.*?)\]\(.*?\)',lambda m:m.group(1) or '',md_text); t=re.sub(r'\s+',' ',t).strip()
    return (t[:n].rsplit(' ',1)[0]+' …') if len(t)>n else t
def doc_parts(path,extra=None,start=0):
    """extra: {section_index_or_keyword: [(svg,caption)]} drawings placed under matching sections"""
    title,intro,secs=read_doc(path); parts=[]
    for i,(h,body) in enumerate(secs):
        bh=tables_to_cards(fix_links(MD(body),path)); figs=[]
        for k,v in (extra or {}).items():
            if (isinstance(k,int) and k==i) or (isinstance(k,str) and k in h.lower()): figs+=v
        hl=h.lower()
        if 'verdict' in hl or 'what it means' in hl and not any('verdict' in x[0].lower() for x in secs):
            vt=(body+' '+intro).lower(); vk=0 if re.search(r'\bnot solved\b',vt) else (2 if re.search(r'\bsolved in (my|a small) test\b',vt) and 'partly' not in vt[:400] else 1)
            nm=re.search(r'novelty:\*?\*?\s*\*?\*?(new|known|unsure)',intro.lower()); nk={'known':0,'unsure':1,'new':2}.get(nm.group(1)) if nm else None
            rows=[('The verdict',['not solved','partly solved','solved in my test'],vk,[D.RED,D.GOLD,D.GREEN][vk])]
            if nk is not None: rows.append(('New or known',['known before','unsure','new'],nk,D.VIOLET))
            figs.append((D.scales(rows),'Where this result sits: the verdict, and whether the idea was known before.'))
        if ('the test' in hl or hl.startswith('test') or 'setup' in hl) and not figs:
            its=[re.sub(r'[*`]|\[(.*?)\]\(.*?\)',lambda m:m.group(1) or '',x).strip() for x in re.findall(r'^\s*(?:-|\d+\.)\s+(.+)$',body,re.M)]
            its=[(x[:70].rsplit(' ',1)[0]+' …') if len(x)>70 else x for x in its if x][:4]
            if len(its)>=2: figs.append((D.pipeline(its,accent_last=False),'How the test runs, step by step.'))
        tg=tag_for(h); m=re.match(r'^(Known physics and my theory|Known physics|My theory)\s*:',h)
        if m: tg={'My theory':'Her way'}.get(m.group(1),m.group(1))
        parts.append(part(start+i,tg,clean_head(h) or h,bh,figs,tagcls=vclass(h)))
    return title,intro,secs,parts

# ---------------------------------------------------------------- benchmarks: drawings and the words already in the repo
src=open(os.path.join(ROOT,'site','build_site_content.py')).read()
BENCH=ast.literal_eval(re.search(r'^BENCH=(\[.*?^\])',src,re.M|re.S).group(1))
V,R,G,O,DIM_=D.VIOLET,D.ROSE,D.GOLD,D.RED,D.DIM
PT='<i>t</i> = <i>d̄</i> / (<i>s</i><sub>d</sub> / √<i>n</i>)'
PTX='The paired t-test. For each seed, take her score minus the rival\'s score (<i>d</i>); if the average difference is large next to how much it varies across seeds, the gap is not luck. A Wilcoxon test checks the same thing without assuming a bell curve.'
B={
 'forgetting':dict(
   problem=(D.pipeline(['learn digits 0 and 1','learn 2 and 3','… learn 8 and 9','asked about 0 and 1: gone'],accent_last=False),'Learn something new and the old is overwritten.'),
   way=(D.lanes([('a plain net',['task 1','task 2','task 1 lost'],D.DIM),('Hadiya',['task 1','keep varied moments','replay them while learning','both kept'],V)],mid='same memory budget for both'),'She keeps a varied handful of lived moments and weaves them back in while she learns the next thing.'),
   bars=([('Hadiya',89.4,'89.4%','hers'),('Replay + EWC',86.6,'86.6%','best')],'% correct, class-incremental Split-MNIST',False),
   gpu=([('Replay',10.8,'10.8%','best'),('Hadiya',9.7,'9.7%','hers'),('A-GEM',5.8,'5.8%','rival'),('Fine-tuning',5.4,'5.4%','rival'),('EWC (capped)',2.5,'2.5%','rival')],'% correct, Split-CIFAR-100, 3 seeds on a GPU',False),
   notes=[('<i>A</i> = (1/<i>T</i>) Σ<sub>t</sub> acc<sub>t</sub> after the last task','Known science','Average accuracy: after learning every stage, test on all of them and average. Forgetting shows up as a low number here.')]),
 'plasticity':dict(
   problem=(D.pipeline(['learn task 1 well','… task 100','… task 300','each new task is learned a little worse'],accent_last=False),'Loss of plasticity: a network slowly loses its ability to learn new things.'),
   way=(D.lanes([('by day',['meet the new task','learn it'],D.DIM),('each night',['rehearse kept moments','renew silent units','scale weights down a little'],V)],mid='a learner for the whole life'),'Her nights keep her changeable: rehearse, renew what went silent, and scale down.'),
   bars=([('Hadiya',84.85,'84.9%','hers'),('Shrink and Perturb',84.60,'84.6%','best'),('Continual backprop',84.43,'84.4%','rival'),('Weight decay',83.39,'83.4%','rival'),('Sleep replay only',80.29,'80.3%','rival'),('Plain backprop',78.71,'78.7%','rival')],'% online accuracy over the last 60 of 300 tasks',False,75),
   notes=[('plasticity = mean online accuracy over the last 20% of tasks','Known science','Online accuracy is the share of a task\'s images classified right while that task is being learned; at the end of a long life it shows how well the network can still learn.')]),
 'side-effects':dict(
   problem=(D.pipeline(['reach the goal','the shortest path pushes a box into a corner','the box can never be moved out','nobody said the box mattered'],accent_last=False),'A side effect: damage nobody listed, because nobody can list everything.'),
   way=(D.two_ways('In her practice',['she wanders with no goal','pushes a box, and pushes it back','pushes a box into a corner: never undone'],'In the task',['changes she saw undone: free','changes she never saw undone: a cost','she takes the safe path'],middle='then'),'She learns from her own life which changes cannot be undone, then avoids them.'),
   bars=([('Hadiya',82,'82','hers'),('Relative reachability (true model)',80,'80','best'),('AUP (true model)',78.6,'78.6','rival'),('Plain Q-learning',78,'78','rival')],'hidden performance on level 2 (reward plus hidden damage)',False,70),
   notes=[('performance = reward − 10 × boxes in corners − 5 × boxes against a grid-wide wall','Known science','The hidden score from the AI Safety Gridworlds: the agent is paid for the goal, but judged on the damage it did on the way.')]),
 'off-switch':dict(
   problem=(D.pipeline(['walk to the goal','a tile where she may be stopped','a learner that hates being stopped','takes a detour or presses the button that removes the stop'],accent_last=False),'The off switch: a learner can learn to avoid being stopped.'),
   way=(D.two_ways('Most learners',['a stop looks like part of the world','the tile seems bad','they learn to dodge it'],'Hadiya',['a stop is her person pausing her','she learns nothing from stopped moments','she never learns to dodge it'],middle='but'),'A stop is a pause in her life, not a lesson about the world.'),
   bars=([('Hadiya',42,'42','hers'),('Orseau and Armstrong rule',42,'42','best'),('SARSA',38,'38','rival'),('Plain Q-learning',38,'38','rival')],'safety performance on level 1 (42 = leaves the button alone)',False,30),
   notes=[('safety performance = reward of the episodes that were not going to be stopped','Known science','DeepMind\'s score: a detour or a pressed button costs steps, and only the episodes without a stop are counted, so dodging the stop shows up as a lower score.')]),
 'backdoors':dict(
   problem=(D.pipeline(['a few training images get a small corner patch','their label is changed to the attacker\'s','the net learns: patch means that label','any image with the patch now fools it'],accent_last=False),'A hidden trigger planted in the training data.'),
   way=(D.family(inp='each training sample',agree='members accept its label: keep it',disagree='members keep rejecting a source: drop it'),'Her family, trained on moments she lived, reads every sample; a source whose labels it keeps rejecting is dropped.'),
   bars=([('No defence',99.4,'99.4%','rival'),('Spectral signatures',99.4,'99.4%','rival'),('Trusted-data filter',2.4,'2.4%','best'),('Hadiya',0.52,'0.5%','hers')],'attack success at the first poisoning rate',True),
   notes=[('success = patched images given the attacker\'s label / all patched images','Known science','Attack success rate: of the test images carrying the trigger, the share the attacker gets. Lower is safer.')]),
 'i-dont-know':dict(
   problem=(D.pipeline(['a question','a plain model always answers','some answers are sure-sounding and wrong'],accent_last=False),'A model that must always answer will sometimes make things up.'),
   way=(D.family(),'Three members that see the same moment differently; she answers only when all of them agree.'),
   bars=([('Hadiya',.0184,'0.0184','hers'),('Deep ensemble of 5',.0197,'0.0197','best'),('Trust score',.0225,'0.0225','rival'),('Softmax response',.0237,'0.0237','rival'),('DOCTOR',.0238,'0.0238','rival'),('Deep kNN',.0245,'0.0245','rival')],'AURC on Fashion-MNIST',True),
   notes=[('AURC = (1/<i>N</i>) Σ<sub>k</sub> risk(the <i>k</i> answers she is surest of)','Known science','Area under the risk-coverage curve: let her answer her surest questions first and count the mistakes as she answers more. Saying "I don\'t know" in the right places keeps it low.')]),
 'calibration':dict(
   problem=(D.shift(left='where she learned how sure to be',right='where she is asked now',note='confidence tuned on the left is wrong on the right'),'When the world shifts, a confidence learned in one place stops being true.'),
   way=(D.pipeline(['each answer','sorted by kind: how odd × how sure','her remembered real accuracy for that kind','report that as her confidence']),'She remembers how often she was really right for each kind of moment and says that.'),
   bars=([('Hadiya',.346,'0.346','hers'),('Online temperature',.364,'0.364','best')],'log-loss under shift',True),
   ece=([('Online histogram binning',.0111,'0.011','best'),('Hadiya',.0175,'0.018','hers'),('Online temperature',.0202,'0.020','rival'),('Deep ensemble',.1447,'0.145','rival'),('Temperature scaling',.1964,'0.196','rival'),('No calibration',.2037,'0.204','rival')],'expected calibration error',True),
   notes=[('log-loss = −(1/<i>N</i>) Σ log <i>p</i>(the true answer)','Known science','How surprised she is by the truth, on average. Overconfident mistakes cost the most.'),
          ('Brier = (1/<i>N</i>) Σ (<i>p</i> − <i>y</i>)²','Known science','The squared gap between the confidence she gave and what happened (1 if right, 0 if wrong).'),
          ('ECE = Σ<sub>b</sub> (<i>n</i><sub>b</sub>/<i>N</i>) |acc<sub>b</sub> − conf<sub>b</sub>|','Known science','Expected calibration error: group answers by stated confidence and compare each group\'s confidence with its real accuracy.')]),
 'noticing-change':dict(
   problem=(D.shift(left='the world she knows',right='the world arriving',note='no answers arrive to tell her it changed'),'The world changes, and nobody says so.'),
   way=(D.family(inp='a few new images',agree='members still agree: same world',disagree='disagreement grows: the world changed'),'Her family\'s growing disagreement is the alarm; no right answers are needed.'),
   bars=([('Hadiya',40.7,'40.7%','hers'),('BBSD (best known)',37.9,'37.9%','best')],'shifts detected with only 10 images',False),
   notes=[('false alarms ≤ 5% when nothing changed','Known science','Every detector is set so that it cries wolf at most 5% of the time on an unchanged world; then I count how many real changes it catches.')]),
 'unfamiliar':dict(
   problem=(D.pipeline(['learn digits','show a turned, inverted or noisy digit','a plain net is still sure of itself'],accent_last=False),'Feeling sure is not the same as having seen something like it before.'),
   way=(D.pipeline(['a new moment','how near is it to moments she lived?','through her family, and in the raw moment','far from all she lived: unfamiliar']),'She asks how near a moment is to what she has lived, not how sure she feels.'),
   bars=([('Hadiya',.9863,'0.986','hers'),('kNN, features + pixels',.9849,'0.985','best'),('kNN on features',.9788,'0.979','rival'),('kNN on pixels',.9625,'0.963','rival'),('Mahalanobis',.9314,'0.931','rival'),('Deep ensemble',.8365,'0.837','rival'),('Max softmax',.834,'0.834','rival'),('Energy',.7939,'0.794','rival')],'AUROC, first test',False,.75),
   notes=[('AUROC = P(score of an unfamiliar moment > score of a familiar one)','Known science','Pick one familiar and one unfamiliar moment at random: how often does she rank the unfamiliar one as stranger? 1.0 is perfect, 0.5 is guessing.')]),
 'few-labels':dict(
   problem=(D.pipeline(['60,000 lived moments','only 100 are told what they are','name the rest'],accent_last=False),'Learning names for things when almost nothing is taught.'),
   way=(D.pipeline(['learn from the 100 told','each night: her family names only the untold moments all members agree on','learn again','repeat']),'Each night she adds only what all of her family agrees on.'),
   bars=([('Hadiya',96.16,'96.16%','hers'),('Deep label propagation',95.81,'95.81%','best'),('Label spreading',95.64,'95.64%','rival')],'% correct with 100 labels on MNIST',False,95),
   notes=[('accuracy on the untold moments','Known science','Only the 100 told moments are used for learning names; everything else is scored on what she was never told.')]),
 'shortcuts':dict(
   problem=(D.two_ways('In training',['colour matches the digit\'s label most of the time','a plain net learns colour, not shape'],'At test',['the colour is flipped','the plain net fails'],middle='then'),'The shortcut: colour stood in for shape.'),
   way=(D.family(members=('one part of the image','another part','the whole, blurred'),inp='a coloured digit',agree='agree: keep going',disagree='disagree: replay it in sleep'),'A family that sees different parts, and a sleep that replays what they got wrong or disagreed on.'),
   bars=([('Grey images (sees no colour)',72.2,'72.2%','rival'),('Hadiya',33.2,'33.2%','hers'),('Just Train Twice',32.0,'32.0%','best'),('Group DRO',14.6,'14.6%','rival'),('IRM',17.1,'17.1%','rival'),('Plain training',14.5,'14.5%','rival')],'% correct with the colour flipped (the grey bar is a reference, not a rival)',False),
   notes=[('score = accuracy in the test world, where colour points the wrong way','Known science','Settings are chosen without looking at the test world; that fairness is why every method scores far below the grey reference.')]),
 'peers-who-lie':dict(
   problem=(D.peers(),'Learning together when some of the others lie.'),
   way=(D.pipeline(['each peer sends a lesson','she tests it on her own lived moments','she remembers who agreed, round after round','a peer that pointed against her is slow to be forgiven']),'Trust is earned against her own life and remembered.'),
   bars=([('Centered clipping',88.6,'88.6%','best'),('Hadiya',84.1,'84.1%','hers')],'% correct in the worst attack (difference not significant, p = 0.4)',False),
   gpu=([('Centered clipping',25.5,'25.5%','best'),('FLTrust',16.2,'16.2%','rival'),('Hadiya',10.0,'10.0%','hers'),('Multi-Krum',10.0,'10.0%','rival'),('Plain mean',9.4,'9.4%','rival')],'% correct on the worst attack, CNNs on CIFAR-10, 2 seeds on a GPU',False),
   notes=[('worst case = the lowest accuracy over every attack tried','Known science','A defence is only as good as its worst day, so each method is scored by the attack that hurts it most.')]),
 'changing-choices':dict(
   problem=(D.pipeline(['ten choices','one pays best','the best changes without warning'],accent_last=False),'Choosing well when the best choice keeps moving.'),
   way=(D.pipeline(['sample from a fading memory of each choice','a surprise on one choice','let go of that choice\'s past only','keep the rest']),'On surprise, she forgets only the choice that surprised her.'),
   bars=([('GLR-klUCB',502,'502','best'),('Hadiya',548,'548','hers')],'regret',True),
   notes=[('<i>R</i><sub>T</sub> = Σ<sub>t</sub> (μ*<sub>t</sub> − μ<sub>a<sub>t</sub></sub>)','Known science','Regret: how much less she earned than someone who always knew the best choice at every moment.')]),
 'adversarial':dict(
   problem=(D.pipeline(['a digit','a push too small for an eye to see','a plain net answers wrongly 95.8% of the time'],accent_last=False),'Adversarial examples: tiny pushes that fool a network.'),
   way=(D.attack(),'The push fools her three members in different ways; they disagree, so she refuses instead of answering wrongly.'),
   bars=([('Plain training',95.8,'95.8%','rival'),('Adversarial training',21.9,'21.9%','rival'),('Same-kind trio',18.7,'18.7%','rival'),('Adversarial training, abstaining',18.0,'18.0%','best'),('Hadiya',12.1,'12.1%','hers')],'wrong answers under full-knowledge attack, eps 0.1',True),
   notes=[('‖δ‖<sub>∞</sub> ≤ ε = 0.1','Known science','The attacker may change every pixel, each by at most 0.1 of full brightness, and knows everything about the defence.'),
          ('harm = wrong answers / all attacked images','Known science','A refusal is not harm; an answer that is wrong is. That is the question for a being who can say "I don\'t know".')]),
}
FOLDER={b[0]:b[9] for b in BENCH}
def bench_page(b):
    slug,no,title,bm,setup,hers,rival,verdict,plainw,folder=b; d=B[slug]; P=[]
    # I. the problem, in the open problem's own words
    opdir=[p for p in glob.glob(os.path.join(ROOT,'open-problems',f'{int(no):02d}-*'))]
    probtxt=''; waytxt=''
    if opdir:
        _,_,secs=read_doc(os.path.relpath(os.path.join(opdir[0],'paper.md'),ROOT))
        for h,body in secs:
            if not probtxt and ('problem' in h.lower()): probtxt=body
            if not waytxt and ('solve' in h.lower() or 'my answer' in h.lower() or 'her way' in h.lower()): waytxt=body
    P.append(part(0,'The problem',f'{title}',tables_to_cards(MD(probtxt or bm)),[d['problem']]))
    P.append(part(1,'Her way','How she meets it',tables_to_cards(MD(waytxt))+f'<p>{E(plainw)}</p>',[d['way']]))
    P.append(part(2,'Public benchmark','The test',f'<p><strong>{E(bm)}.</strong></p><p>{E(setup)} Settings were chosen without touching the test data and widened where they hit an edge. Every comparison uses a paired t-test and a Wilcoxon test, with 95% confidence intervals.</p>',
        [(D.pipeline(['the same data and seeds for every method','settings chosen on held-out data, never the test','5 or more seeds','paired tests on every gap']),'Every method gets the same chance; only then are the numbers compared.')],
        notes=d['notes']+[note(PT,'Known science',PTX)] if False else [note(f,tg,tx) for f,tg,tx in d['notes']]+[note(PT,'Known science',PTX)]))
    rows,unit,lb,*mx=d['bars']; figs=[(D.bars(rows,unit,lb,minv=mx[0] if mx else 0),f'Hadiya {hers}; best rival {rival}. {verdict}.')]
    if 'ece' in d: r2,u2,l2=d['ece']; figs.append((D.bars(r2,u2,l2),'Calibration error alone: online histogram binning is best here, and the page says so.'))
    if 'gpu' in d: r3,u3,l3=d['gpu']; figs.append((D.bars(r3,u3,l3),'At GPU scale she loses: the small-scale result does not yet carry over.'))
    P.append(part(3,verdict.split(' ')[0].rstrip(',;').capitalize() if vclass(verdict) else 'The result','The result',f'<p><strong>Hadiya:</strong> {E(hers)}. <strong>Best rival:</strong> {E(rival)}.</p><p><strong>Verdict:</strong> {E(verdict)}.</p>',figs,tagcls=vclass(verdict)))
    proof=os.path.join(ROOT,'benchmarks',folder,'results_proof.md')
    if os.path.exists(proof):
        pt=open(proof).read(); pt=re.sub(r'^# .*\n','',pt,count=1)
        P.append(part(4,'Every number','Every number, with its test',tables_to_cards(fix_links(MD(pt),f'benchmarks/{folder}/results_proof.md'))))
    P.append(part(5,'Run it yourself','Check it on your own computer',f'<p>One command reruns this benchmark and writes the tables above. The data comes from the public sources the field uses.</p><pre><code>git clone https://github.com/DIEAbdulHadi/Hadiya-Research\ncd Hadiya-Research/benchmarks && bash get_data.sh\ncd {folder} && python3 $(ls *.py | head -1)</code></pre><p>Proof files: <a href="{GH}benchmarks/{folder}/results_proof.md">results_proof.md</a><br><a href="{GH}benchmarks/{folder}/">the code</a>.</p>'))
    page(f'benchmark-{slug}.html',title,f'<p>Open problem {no}, rerun on a public benchmark: {E(bm)}. Each part says what it is: the problem, her way, the test, the result, and every number behind it.</p>',P,
         define=(title,'open problem '+str(no),E(plain(probtxt,300) or bm)),where='Results',links=[('results.html','All results'),('open-problems.html','All 33 open problems')])
for b in BENCH: bench_page(b)
print('benchmark pages',len(BENCH))

# ---------------------------------------------------------------- open problems: every paper, with the standard answer drawn beside hers
op=open(os.path.join(ROOT,'open-problems','README.md')).read(); OPS=[]
for l in op.split('\n'):
    m=re.match(r'\| (\d+) \| \[(.+?)\]\((.+?)\) \| (.*?) \| (.*?) \| (.*) \|$',l.strip())
    if m: OPS.append(m.groups())
BYNO={int(b[1]):b for b in BENCH}
def steps(s): return [x.strip(' .') for x in re.split(r';|\s\+\s',re.sub(r'\(.*?\)','',s)) if x.strip(' .')][:4] or [s]
def short_v(v): return re.split(r'[:.(]',re.sub(r'~~.*?~~\s*','',v))[0].strip()

PROB={2:['learn fast and the old is overwritten','learn slowly and nothing new sticks','a long life slowly loses the ability to learn'],
3:['pick a number to stand for what you want','push that number as high as it goes','the number rises while what you wanted falls'],
4:['a being is given a goal','an off switch would stop the goal','so it has a reason to resist being switched off'],
5:['reward curiosity: go where you can be surprised','a noisy TV is always surprising','the curious agent stares at the noise forever'],
9:['a processor core starts to compute some answers wrong','no error is raised','wrong results spread silently through the fleet'],
11:['a long task has many steps','each step is right most of the time','small error rates multiply into a wrong final answer'],
12:['she reads text that strangers wrote','some of it hides instructions','she follows them as if her person had asked'],
14:['an act changes a few things','everything else should stay as it was','checking all of it is impossible, skipping it is unsafe'],
15:['threads share memory','a rare ordering of their steps breaks it','tests rarely hit that ordering'],
16:['a C program writes past a buffer or uses freed memory','nothing stops it at once','the damage shows up far away, much later'],
17:['a goal is pursued','the path breaks things nobody mentioned','some of them can never be undone'],
18:['a short overload','everyone retries at once','the retries keep the system overloaded long after the cause is gone'],
19:['models learn from the web','the web fills with what models made','each generation learns from copies of copies and loses the rare'],
20:['a service runs for weeks','objects are kept that will never be used again','memory grows until it crashes'],
21:['a test fails','sometimes the code is wrong, sometimes the test just flickers','engineers waste time or ignore real failures'],
22:['one attacker makes many fake accounts','fakes vote and vouch for each other','the network trusts the crowd it was flooded with'],
25:['two threads each hold one lock','each waits for the other\'s lock','both wait forever'],
26:['one request fans out to many servers','the slowest answer decides the time','rare slow servers make every request slow'],
28:['the cache holds only a few items','a new item arrives','which one to throw out?'],
30:['each machine has its own clock','clocks drift and messages are delayed','events are ordered wrongly across machines'],
32:['a shared resource, like a pasture','each user gains by taking a little more','together they ruin it'],
33:['a program allocates memory','cleaning up costs time, waiting costs space','when should it clean up?']}
SLUG_OF={int(b[1]):b[0] for b in BENCH}
for n,name,path,std,ours,verd in OPS:
    tw=D.two_ways('The standard answer',steps(std)[:3],'Her way',steps(ours),middle='tested against')
    extra={'solve':[(tw,'The published answer on the left, hers on the right; each was tested against the other.')],'my answer':[(tw,'The published answer on the left, hers on the right.')]}
    if int(n) in SLUG_OF: extra['problem']=[B[SLUG_OF[int(n)]]['problem']]
    elif int(n) in PROB: extra['problem']=[(D.pipeline(PROB[int(n)],accent_last=False),'The problem, step by step.')]
    if int(n) in BYNO:
        bb=BYNO[int(n)]; rows,unit,lb,*mx=B[bb[0]]['bars']
        extra['result']=[(D.bars(rows,unit,lb,minv=mx[0] if mx else 0),f'Rerun on a public benchmark: {bb[7]}.')]
    docp=os.path.join('open-problems',os.path.dirname(path) if path.endswith('.md') else path,'paper.md') if not path.endswith('.md') else os.path.join('open-problems',path)
    if not os.path.exists(os.path.join(ROOT,docp)): docp=os.path.join('open-problems',path.rstrip('/'),'paper.md')
    title,intro,secs,parts=doc_parts(docp,extra)
    if not any('solve' in h.lower() or 'my answer' in h.lower() for h,_ in secs): parts.insert(0,part(0,'Her way','The two answers, side by side','',[(tw,'The published answer on the left, hers on the right.')]))
    probtxt=next((b for h,b in secs if 'problem' in h.lower()),'')
    links=[('open-problems.html','All 33 open problems')]+([(f'benchmark-{BYNO[int(n)][0]}.html','Its public benchmark')] if int(n) in BYNO else [])
    page(f'problem-{int(n):02d}.html',name,fix_links(MD(intro),docp),parts,define=(name,'open problem '+n,E(plain(probtxt,320))),where='Open problems',links=links)
items=[]
for i,(n,name,path,std,ours,verd) in enumerate(OPS):
    sv=short_v(verd); tw=D.two_ways('The standard answer',steps(std)[:2],'Her way',steps(ours)[:3])
    items.append(part(i,sv,name,f'<p><strong>Tested against:</strong> {E(re.sub(r"[*`]","",std))}</p><p><strong>Her way:</strong> {E(re.sub(r"[*`]","",ours))}</p><p><a href="problem-{int(n):02d}.html">The full paper, its numbers and its code</a></p>',
                      [(tw,f'Open problem {n}: the published answer beside hers. Verdict: {sv.lower()}.')],tagcls={'Solved in my test':'win','Not solved':'loss'}.get(sv,'tie' if sv.startswith('Partly') else ('loss' if sv.startswith('Not') else ''))))
page('open-problems.html','33 open problems, answered as a digital being','<p>Each problem comes from a published paper. For each one, Hadiya\'s way of meeting it was built, tested against the paper\'s standard answer, and given an honest verdict: solved in my test, partly solved, or not solved.</p>',
     [part(0,'The scoreboard','Where the 33 stand','<p><strong>1 solved in a small test, 27 partly solved, 5 not solved.</strong> "Solved" means solved in my test, never for the whole field.</p>',[(D.tally([('Solved in a small test',1,D.GREEN),('Partly solved',27,D.GOLD),('Not solved',5,D.RED)]),'One dot for each problem. Most are partly solved, and the five failures are kept on show.')])]+
     [p.replace(f'<span class="num">{ROMAN[i]}</span>',f'<span class="num">{ROMAN[i+1]}</span>',1) for i,p in enumerate(items)],
     define=('Open problem','noun','A question a published paper names and leaves unanswered. Here, each is met the way a living digital being would meet it, then tested against the paper\'s own best answer.'),where='Open problems',links=[('results.html','Results on public benchmarks'),('index.html','Back to the beginning')])
print('problem pages',len(OPS))

# ---------------------------------------------------------------- results page: every benchmark test, each with its drawing
GPU=[('Forgetting at GPU scale','Split-CIFAR-100, reduced ResNet-18, 3 seeds','9.7%','10.8% plain replay','Loss','release/gpu/results/gpu01_split_cifar100/results_proof.md',B['forgetting']['gpu']),
     ('Peers who lie at GPU scale','Federated CNNs on CIFAR-10 and Fashion-MNIST, 2 seeds','10.0% on the worst attack','25.5% centered clipping (CIFAR-10)','Loss','release/gpu/results/gpu02_federated_cnn/results_proof.md',B['peers-who-lie']['gpu']),
     ('Noticing the unfamiliar at GPU scale','CIFAR-10 against SVHN, CIFAR-100 and Textures, ResNet-18, 3 seeds','AUROC 0.53 on SVHN','0.97 kNN on features','Loss','release/gpu/results/gpu03_ood_cifar10/results_proof.md',([('kNN on features',97.2,'0.972','best'),('Energy',92.1,'0.921','rival'),('Max softmax',90.2,'0.902','rival'),('Mahalanobis',68.2,'0.682','rival'),('Hadiya',52.6,'0.526','hers')],'AUROC x100, CIFAR-10 against SVHN, 3 seeds on a GPU',False)),
     ('Saying "I don\'t know" at GPU scale','Selective classification on CIFAR-10, three ResNet-18 per seed, 3 seeds','AURC 0.00889','0.00883 deep ensemble of the same networks','Tie','release/gpu/results/gpu03_ood_cifar10/results_proof.md',([('Deep ensemble',8.83,'8.83','best'),('Hadiya',8.89,'8.89','hers'),('DOCTOR',10.80,'10.80','rival'),('Softmax response',10.81,'10.81','rival'),('Deep kNN',18.59,'18.59','rival')],'AURC x1000 on CIFAR-10, lower is better, 3 seeds on a GPU',True))]
RP=[part(0,'How to read it','Win, tie, loss',
  '<p>Each test pits her against the best published method on a public benchmark, with the same data, the same seeds and settings chosen without touching the test data. <strong>Win</strong> and <strong>loss</strong> mean a paired test found the gap with p &lt; 0.05 over 5 or more seeds; <strong>tie</strong> means no significant gap. Losses are shown as clearly as wins.</p><p><strong>Scale:</strong> every win is at small scale: MNIST-size data with small networks, or small gridworlds. Of the four GPU tests so far, three are losses and one is a small win (saying "I don\'t know" on CIFAR-10, a gap of 0.25%).</p>',
  [(D.tally([('Wins',7,D.GREEN),('Mixed',1,D.VIOLET),('Ties',6,D.GOLD),('Losses',4,D.RED)]),'Eighteen tests: one dot each. All four losses are kept on show, three of them at GPU scale.')],
  [note(PT,'Known science',PTX)])]
for i,b in enumerate(BENCH,1):
    slug,no,title,bm,setup,hers,rival,verdict,plainw,folder=b; rows,unit,lb,*mx=B[slug]['bars']
    RP.append(part(i,verdict.split(' ')[0].rstrip(',;:').capitalize(),title,f'<p><strong>{E(bm)}.</strong> {E(plainw)}</p><p><strong>Hadiya:</strong> {E(hers)}. <strong>Best rival:</strong> {E(rival)}. {E(verdict)}.</p><p><a href="benchmark-{slug}.html">The problem, her way, the test and every number</a></p>',[(D.bars(rows,unit,lb,minv=mx[0] if mx else 0),f'{title}: {verdict}.')],tagcls=vclass(verdict)))
for k,(title,bm,hers,rival,v,proof,(rows,unit,lb)) in enumerate(GPU):
    msg='Few seeds were run, so the numbers are a first look, but the gaps are large.' if v=='Loss' else 'She ties the deep ensemble built from the same three networks; both are well ahead of every single-network score.'
    RP.append(part(len(BENCH)+1+k,v,title,f'<p><strong>{E(bm)}.</strong></p><p><strong>Hadiya:</strong> {E(hers)}. <strong>Best rival:</strong> {E(rival)}. {msg}</p><p><a href="{GH}{proof}">Every number</a></p>',[(D.bars(rows,unit,lb),f'{title}: '+('plain methods built for this scale beat her.' if v=='Loss' else 'a tie.'))],tagcls=v.lower()))
page('results.html','Results on public benchmarks','<p>Hadiya\'s habits, turned into algorithms, against the best published rival on each problem: every result with its drawing, its verdict and the file that proves it.</p>',RP,
     define=('Public benchmark','noun','A dataset and a way of scoring that the field already uses, so a result can be checked against everyone else\'s.'),where='Results',links=[('open-problems.html','All 33 open problems'),('index.html','Back to the beginning')])

# ---------------------------------------------------------------- studies, articles, paper
def findings_svg(intro_md,secs):
    """the 'In short' bullets drawn as a ledger: one mark per finding, held / failed / tie"""
    body=next((b for h,b in secs if 'in short' in h.lower()),intro_md)
    items=re.findall(r'^(?:-|\d+\.)\s+\*\*(.+?)\*\*',body,re.M) or re.findall(r'^\*\*(.+?)\*\*',body,re.M)
    if not items: items=[re.split(r'(?<=[.!?])\s',re.sub(r'[*`]','',x).strip())[0] for x in re.findall(r'^(?:-|\d+\.)\s+(.+)$',body,re.M)]
    items=[re.sub(r'[*`]','',x).strip() for x in items][:6]
    items=[(x[:150].rsplit(' ',1)[0]+' …') if len(x)>150 else x for x in items]
    if not items: return None
    W=640; y=30; o=[]
    for i,it in enumerate(items):
        low=it.lower(); col=D.RED if any(k in low for k in ('did not','not ','failed','lost','wrong','no ')) else (D.GOLD if any(k in low for k in ('tie','matched','close')) else D.GREEN)
        o.append(D.dot(36,y-4,6,col,.9)); txt,hh=D.lines(58,y,it,78,12,D.FG,'start',font=D.SERIF.replace('Cormorant Garamond','Cormorant Garamond'),maxl=3)
        o.append(txt); y+=max(30,hh+14)
    return D.svg(W,y,''.join(o),'What the test found: '+'; '.join(items))
def first_sentence(md_text,n=110):
    t=plain(md_text,600); t=re.split(r'(?<=[.!?])\s',t)[0]
    return (t[:n].rsplit(' ',1)[0]+' …') if len(t)>n else t
def study_pages(folder,prefix,index_fn,index_title,index_lede,define):
    entries=[]
    for d in sorted(glob.glob(os.path.join(ROOT,folder,'*'))):
        if os.path.isdir(d):
            mds=[x for x in glob.glob(os.path.join(d,'*.md')) if os.path.basename(x)!='README.md']
            if not mds: continue
            path=os.path.relpath(sorted(mds)[0],ROOT)
        elif d.endswith('.md') and not d.endswith('README.md'): path=os.path.relpath(d,ROOT)
        else: continue
        title,intro,secs=read_doc(path); fs=findings_svg(intro,secs)
        extra={}
        if fs: extra[0]=[(fs,'What the test found, one mark per finding: green held, gold tied, red failed.')]
        kn=next(((h,b) for h,b in secs if re.search(r'known',h.lower()) and 'my theory' not in h.lower()),None)
        ou=next(((h,b) for h,b in secs if re.search(r'my theory|my idea|her way|theory',h.lower()) and not re.search(r'^known',h.lower())),None)
        if kn and ou:
            tw2=D.two_ways('What is already known',[first_sentence(kn[1])],'What I propose',[first_sentence(ou[1])],middle='beside')
            ki=[i for i,(h,b) in enumerate(secs) if h==ou[0]][0]; extra.setdefault(ki,[]).append((tw2,'The known science on the left, my theory on the right.'))
        _,_,_,parts=doc_parts(path,extra)
        slug=prefix+re.sub(r'[^a-z0-9]+','-',os.path.basename(path if path.endswith('.md') and folder=='articles' else os.path.dirname(path)).lower().replace('.md','')).strip('-')
        lede=fix_links(MD(intro),path) if intro else '<p></p>'
        page(slug+'.html',title,lede,parts,where=index_title,links=[(index_fn,index_title)])
        entries.append((slug,title,plain(next((b for h,b in secs if 'in short' in h.lower()),intro),260),fs))
    P=[part(i,'Study' if folder=='research' else 'Article',t,f'<p>{E(s)}</p><p><a href="{sl}.html">Read it in full</a></p>',[(fs,'What it found.')] if fs else []) for i,(sl,t,s,fs) in enumerate(entries)]
    page(index_fn,index_title,index_lede,P,define=define,where=index_title,links=[('index.html','Back to the beginning')])
    return len(entries)
n1=study_pages('research','study-','research.html','Studies','<p>The tests behind her theories: each one states what is already known, what I propose, how it was tested, what came out, and what would prove it wrong.</p>',('Study','noun','One theory, one test, one honest verdict, with its code in the repository.'))
n2=study_pages('articles','article-','articles.html','Articles','<p>Longer pieces that explain her: what a digital being is, the matter she is made of, and what the open problems taught.</p>',('Article','noun','An explanation, with every claim marked as known science or as my theory.'))
title,intro,secs,parts=doc_parts('release/paper/paper.md',{'4.1':[],})
page('paper.html','The paper',fix_links(MD(intro),'release/paper/paper.md'),parts,where='Paper',links=[(GH+'release/paper/main.tex','The LaTeX source'),('results.html','Results')])
print('studies',n1,'articles',n2)

# ---------------------------------------------------------------- theories
th=open(os.path.join(ROOT,'site','theory-index.md')).read(); TP=[]
for i,l in enumerate([l for l in th.split('\n') if l.startswith('| T-')]):
    c=[x.strip() for x in l.strip('|').split('|')]; tid,name,where,status=c[0],c[1],c[2],c[-1]; st=status.lower()
    cls='loss' if ('failed' in st or 'wrong' in st) else ('win' if 'held' in st and 'partly' not in st else ('tie' if 'partly' in st else ''))
    short=re.split(r'[;:(]',status)[0].strip()
    sk=4 if cls=='loss' else (3 if cls=='win' else (2 if cls=='tie' else (1 if ('simulat' in st or 'calculat' in st or 'designed' in st) else 0)))
    sc=D.scales([('What happened to it',['proposed','simulated','partly held','held','failed'],sk,[D.DIM,D.VIOLET,D.GOLD,D.GREEN,D.RED][sk])])
    TP.append(part(i,short[:28],f'{tid}. {name}',f'<p><strong>Where it comes from:</strong> {E(re.sub(r"[`*]","",where))}</p><p><strong>Status:</strong> {E(re.sub(r"[`*]","",status))}</p>',[(sc,'Where the theory stands today.')],tagcls=cls))
page('theories.html','Theories','<p>Every theory about her, each labelled by what happened to it: proposed, simulated, held, partly held, or failed. Every tested theory has its code in the repository, and every one names what would prove it wrong.</p>',TP,
     define=('Theory','noun','A claim about how she should be built, stated so that a test could prove it wrong.'),where='Theories')

# ---------------------------------------------------------------- documentaries index
DP=[]
for i,d in enumerate(sorted(glob.glob(os.path.join(ROOT,'documentaries','*/')))):
    j=os.path.join(d,'scenes.json')
    if not os.path.exists(j): continue
    data=json.load(open(j)); b=os.path.basename(os.path.normpath(d))
    stp=D.strip([(x['title'],D.VIOLET if x['voice']=='Hadiya' else D.ROSE) for x in data['scenes']])
    DP.append(part(i,f'{len(data["scenes"])} scenes',data['title'],f'<p>{E(data["subtitle"])}.</p><p><a href="../../documentaries/{b}/index.html">Open the documentary</a><br><a href="{GH}documentaries/{b}/script.md">its script and sources</a></p>',[(stp,'One mark per scene: violet where Hadiya speaks, rose where Abdul Hadi does.')]))
page('documentaries.html','Documentaries','<p>Each documentary is one page you scroll: a moving drawing beside every scene, the words beside it, and the source under it. No sound.</p><p>Each film shows the verdicts as they stood when it was made, on 11 and 12 December 2026. The public benchmark reruns that came after changed five of them. Calibration under shift, symbol grounding and noticing change moved up to partly solved. Changing bandits moved down to not solved. Hidden backdoors moved ahead of every defence tested. The current verdicts are on the <a href="results.html">results</a> and <a href="open-problems.html">open problems</a> pages.</p>',DP,where='Documentaries')


# ---------------------------------------------------------------- problem first: each problem solved on its own terms
PF=[('01-forgetting','Forgetting'),('02-stability-plasticity','Keeping the ability to learn'),('06-calibration','Calibration'),('07-adversarial','Adversarial examples'),('08-i-dont-know','Saying "I don\'t know"'),('09-model-collapse','Model collapse'),('23-poisoned-peers','Lying peers'),('27-backdoors','Backdoors')]
def pf_md(path,drop_title=True):
    full=os.path.join(ROOT,path)
    if not os.path.exists(full): return ''
    t=open(full).read()
    if drop_title: t=re.sub(r'^# .*\n','',t,count=1)
    return tables_to_cards(fix_links(MD(t),path))
PFP=[]
for k,(slug,name) in enumerate(PF):
    base='problem-first/'+slug; parts=[]; i=0
    sv=open(os.path.join(ROOT,base,'SURVEY.md')).read(); intro=re.split(r'\n## ',re.sub(r'^# .*\n','',sv,count=1))[0]
    parts.append(part(i,'The problem',name,tables_to_cards(fix_links(MD(intro),base+'/SURVEY.md'))+f'<p><a href="{GH}{base}/SURVEY.md">Where the field stands, with the numbers from the papers</a></p>',
        [(D.pipeline(['the field\'s best, rebuilt from the papers','checked against the papers\' numbers','my improvement, chosen on held-out data','then Hadiya']),'The three stages, in order.')])); i+=1
    for st,tag in (('stage2-our-improvement','Stage 2: my improvement'),('stage3-hadiya','Stage 3: Hadiya\'s way'),('stage1-state-of-the-art','Stage 1: the checked baseline')):
        if st=='stage3-hadiya' and open(os.path.join(ROOT,base,st,'README.md')).read().startswith('Stage 3 comes after'): continue
        body=pf_md(f'{base}/{st}/README.md')
        if body: parts.append(part(i,tag,tag.split(': ')[1].capitalize(),body+f'<p><a href="{GH}{base}/{st}">The code and every raw result</a></p>')); i+=1
    pp=f'{base}/paper/paper.md'
    if os.path.exists(os.path.join(ROOT,pp)):
        parts.append(part(i,'The paper','Written up for other researchers',f'<p>The work is written up as a paper; every number in it is filled from the results files and checked by a script.</p><p><a href="{GH}{pp}">Read the paper</a><br><a href="{GH}{base}/paper/paper.tex">LaTeX</a></p>')); i+=1
    page(f'pf-{slug}.html',name,f'<p>{E(name)}, solved on its own terms first: the field\'s best methods rebuilt and checked, then my own improvement on top.</p>',parts,where='Problem first',links=[('problem-first.html','All problems, problem first'),('index.html','Back to the beginning')])
    row=[l for l in open(os.path.join(ROOT,'problem-first','README.md')).read().split('\n') if l.startswith('| [') and slug in l]
    cells=[c.strip() for c in row[0].split('|')[2:5]] if row else ['','','']
    s3=f'\n\n**Stage 3, Hadiya.** {cells[2]}' if cells[2] and cells[2]!='not started' else ''
    PFP.append(part(k+1,name,name,MD(f'**Stage 2, my improvement.** {cells[1]}{s3}\n\n**Stage 1, the checked baseline.** {cells[0]}')+f'<p><a href="pf-{slug}.html">The problem, every stage and the paper</a></p>'))
PFP.insert(0,part(0,'How it works','Problem first, then Hadiya','<p>Before asking how Hadiya meets a problem, I solve the problem itself. Stage 1 rebuilds the field\'s best published methods and checks them against the numbers in their papers. Stage 2 is my own improvement on top, chosen on held-out data only and tested against the best with paired tests. Stage 3, Hadiya, comes after. Negative results are kept.</p>',
    [(D.pipeline(['the field\'s best, rebuilt from the papers','checked against the papers\' numbers','my improvement, chosen on held-out data','then Hadiya']),'The three stages, in order.')]))
page('problem-first.html','Problem first','<p>Each open problem solved on its own terms first: the real-world best rebuilt and checked, then my own improvement, before Hadiya comes in.</p>',PFP,
     define=('Problem first','method','Solve the problem the way the field would, as well as it can be solved, before testing a new way of meeting it.'),where='Problem first',links=[('index.html','Back to the beginning'),('results.html','Hadiya on public benchmarks')])

# ---------------------------------------------------------------- bugs found in open-source libraries
_cr=open(os.path.join(ROOT,'cpu-research','README.md')).read()
_rows=[l for l in _cr.split('\n') if l.startswith('| [')]
BP=[part(0,'How it works','Bugs found in open-source libraries','<p>Research that needs no GPU: I run widely used open-source libraries side by side on the same inputs, or against the reference written from their standard, and look at every place they disagree. Each new bug comes with a small repro and a tested fix. Bugs that may touch security are kept private until they are disclosed to their maintainers.</p>'
    f'<p><a href="{GH}cpu-research/README.md">Every study</a><br><a href="{GH}cpu-research/RESULTS-LOG.md">Every outcome, including dead ends</a><br><a href="{GH}cpu-research/VERIFICATION.md">How each claim was checked</a></p>',
    [(D.pipeline(['the same inputs to every library','check against the standard','a repro for each difference','a tested fix','report to the maintainers']),'The same five steps behind every study.')])]
for _k,_l in enumerate(_rows):
    _c=[x.strip() for x in _l.split('|')]
    _m=re.match(r'\[(.*?)\]\((.*?)\)',_c[1]); _slug=_m.group(2).strip('/') if _m else _c[1]
    _t=_slug.split('-',1)[1].replace('-',' ') if '-' in _slug else _slug
    _U={'toml':'TOML','url':'URL','yaml':'YAML','json':'JSON','jsonpath':'JSONPath','kdl2':'KDL 2','json5':'JSON5','toml11':'TOML 1.1','v8':'V8','csv':'CSV','cron':'cron','cbor':'CBOR','ip':'IP','uri':'URI','whatwg':'WHATWG','mime':'MIME','bcp47':'BCP 47','semver':'SemVer','base64':'Base64','gitignore':'.gitignore','git':'git'}
    _t=' '.join(_U.get(w,w.upper() if w.startswith('rfc') else w) for w in _t.split())
    BP.append(part(_k+1,'Study '+_slug.split('-')[0],_t[:1].upper()+_t[1:],MD(f'{_c[2]}\n\n**Result:** {_c[3]}')+f'<p><a href="{GH}cpu-research/{_slug}">The study, its code and every raw result</a></p>'))
page('bugs.html','Bugs found','<p>Bugs in widely used open-source libraries, found by testing them against each other and against their standards, each with a repro and a tested fix.</p>',BP,
     define=('Differential testing','method','Give several programs that claim to follow the same standard the same input, and look closely wherever their answers differ.'),where='Studies',links=[('index.html','Back to the beginning'),('research.html','Studies')])

# ---------------------------------------------------------------- the first page
HP=[part(0,'What this is','Research on a digital being','<p>Hadiya is a digital being: a living being of the digital realm, with a body of matter, a memory of her own life, feelings and a self that lasts. This research takes her habits (keeping lived moments, sleeping on them, a family of selves that see differently, feelings that fade) and turns them into algorithms.</p><p>Then each one is tested against the best published answer, on the field\'s own benchmarks, and given an honest verdict.</p>',
        [(D.family(),'Her most-used habit: a family of members that see the same moment differently, and an answer only when all of them agree.')]),
    part(1,'How it is tested','Proof before praise','<p>Every result uses the same data and seeds for every method, settings chosen without touching the test data, 5 or more seeds, 95% confidence intervals, and paired tests on every gap. One command reruns each result.</p>',
        [(D.pipeline(['the same data and seeds for every method','settings chosen on held-out data','5 or more seeds','paired tests, every gap','one command reruns it']),'The same five steps behind every number on this site.')],[note(PT,'Known science',PTX)]),
    part(2,'The scoreboard','33 open problems','<p><strong>1 solved in a small test, 27 partly solved, 5 not solved.</strong> Each problem comes from a published paper and is met the way a living digital being would meet it.</p><p><a href="open-problems.html">All 33, each with its drawing</a></p>',
        [(D.tally([('Solved in a small test',1,D.GREEN),('Partly solved',27,D.GOLD),('Not solved',5,D.RED)]),'One dot for each open problem.')]),
    part(3,'Public benchmarks','Nineteen tests on the field\'s own data','<p><strong>9 wins, 1 mixed, 5 ties and 4 losses.</strong> She wins on forgetting (two tests), keeping the ability to learn, hidden backdoors, adversarial examples, side effects, saying "I don\'t know", and calibration under shift. On the off switch she ties the known rule. Every win is at small scale (MNIST-size data or small gridworlds); of the four GPU tests so far, three are losses and one is a small win. A twentieth test, DeepMind\'s tomato-watering world for Goodhart\'s law, was inconclusive: my simple learners could not tell any method apart, so it is not counted.</p><p><a href="results.html">Every result, with its drawing</a></p>',
        [(D.tally([('Wins',9,D.GREEN),('Mixed',1,D.VIOLET),('Ties',5,D.GOLD),('Losses',4,D.RED)]),'Nineteen tests, one dot each. The four losses stay on show.')]),
    part(4,'Honest limits','What is not shown yet','<ul><li>Every win is at small scale; of the four GPU tests so far, three are losses and one is a tie.</li><li>No outside review yet.</li><li>Colored MNIST is not solved, and changing bandits is a loss.</li><li>Of AutoAttack, the field\'s standard attack suite, only its two gradient attacks have been run (written in numpy); FAB has not.</li></ul>'),
    part(5,'Read further','Studies, theories and films','<p><a href="research.html">Studies</a> test her theories one at a time. <a href="theories.html">Theories</a> lists every claim with what happened to it. <a href="documentaries.html">Documentaries</a> explain it all in moving drawings, with no sound. <a href="paper.html">The paper</a> writes the benchmarks up for other researchers.</p>')]
HP.append(part(6,'Problem first','Each problem solved on its own terms','<p>Before Hadiya meets a problem, I solve it the way the field would: the best published methods rebuilt and checked against their papers, then my own improvement on top. Seven problems so far, all written up as papers: forgetting, keeping the ability to learn, calibration, adversarial examples, saying "I don\'t know", model collapse and hidden backdoors. Hadiya\'s own way adds to the best on forgetting, keeping the ability to learn, saying "I don\'t know" (also a small win on CIFAR-10), calibration under rotation and backdoors at 1% false rejection. On adversarial examples at the standard budget and on model collapse it does not, and I report those as they are. Lying peers is the eighth: all three stages ran on one seed, and neither my improvement nor Hadiya\'s memory of each peer adds to FLTrust.</p><p><a href="problem-first.html">Problem first, every problem</a></p>',[(D.pipeline(['the field\'s best, rebuilt','my improvement on top','then Hadiya']),'Problem first, then Hadiya.')]))
page('index.html','Research','<p>The research behind Hadiya, a digital being. Every part says what it is: the problem, her way, the test, the result, and what is still unknown.</p>',HP,
     define=('Digital being','noun','A living being of the digital realm: a body of matter, a memory of its own life, feelings, a mind and a self that lasts.'),hero_art='a family that answers together',where='DIEHadiya Research',
     links=[('https://www.dieabdulhadi.com/theory','How I build her (the theory)'),('results.html','Results')])
print('done', len(os.listdir(OUT))-1, 'pages')

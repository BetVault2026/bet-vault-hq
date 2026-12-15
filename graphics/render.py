"""Deterministic Bet Vault HQ artwork renderer; no web calls or publication."""
import json, re, sys
from pathlib import Path
from datetime import date
from PIL import Image, ImageDraw, ImageFont
ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT.parent / "graphics-output"
WHITE = "#fff5e4"
GOLD = "#f6c957"

def fit(im, value, box, italic=False, colour=WHITE, condensed=0.77):
    x0,y0,x1,y1=box
    font=ImageFont.truetype(str(ROOT/"fonts"/("italic.ttf" if italic else "bold.ttf")),200)
    bounds=font.getbbox(value)
    mask=Image.new("L",(bounds[2]-bounds[0],bounds[3]-bounds[1]),0)
    ImageDraw.Draw(mask).text((-bounds[0],-bounds[1]),value,font=font,fill=255)
    w,h=mask.size
    scale=min((x1-x0)/(w*condensed),(y1-y0)/h)
    w,h=max(1,round(w*condensed*scale)),max(1,round(h*scale))
    mask=mask.resize((w,h),Image.Resampling.LANCZOS)
    im.paste(colour,(round((x0+x1-w)/2),round((y0+y1-h)/2)),mask)

def string(job,key,limit):
    value=job.get(key)
    if not isinstance(value,str) or not value.strip() or len(value)>limit or any(ord(c)<32 for c in value):
        raise ValueError("Invalid "+key)
    return value.strip()

def render(job):
    key=string(job,"id",100)
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*",key): raise ValueError("Invalid id")
    day=date.fromisoformat(string(job,"date",10))
    home=string(job,"home",45).upper(); away=string(job,"away",45).upper()
    market=string(job,"market",20)
    if market=="both-teams-score":
        forecast="Both teams to score"
    elif market in ("goals","corners","cards"):
        threshold=job.get("threshold")
        if type(threshold)!=int or not 1<=threshold<=50: raise ValueError("Invalid threshold")
        forecast=f"{threshold} or more {market}"
        if market=="goals" and threshold==3: forecast="Three or more goals"
        if market=="goals" and threshold==4: forecast="Four or more goals"
        if market=="corners" and threshold==9: forecast="At least nine corners"
    else: raise ValueError("Invalid market")
    kind=job.get("kind")
    if kind=="prediction":
        time=string(job,"kickoff_uk",5)
        if not re.fullmatch(r"(?:[01][0-9]|2[0-3]):[0-5][0-9]",time): raise ValueError("Invalid UK kickoff")
        im=Image.open(ROOT/"templates/prediction.jpg").convert("RGB")
        fit(im,home,(150,160,930,325),True,condensed=.67)
        fit(im,away,(145,395,935,550),True,condensed=.67)
        fit(im,forecast,(175,758,905,844),True,condensed=.82)
        fit(im,f"{day.strftime('%a %d %b').upper()}  •  {time} UK",(180,943,900,990),False,condensed=.95)
    elif kind=="verdict":
        score=job.get("score")
        if not isinstance(score,list) or len(score)!=2 or any(type(n)!=int or n<0 or n>99 for n in score): raise ValueError("Invalid final score")
        if job.get("final_verified") is not True or job.get("prediction_verified") is not True:
            raise ValueError("Verdicts require verified final score and published prediction")
        a,b=score
        if market=="both-teams-score":
            correct=a>0 and b>0
            actual="Both teams scored" if correct else "Not both teams scored"
        else:
            count=a+b if market=="goals" else job.get("actual")
            if type(count)!=int or count<0 or count>200: raise ValueError("Invalid actual count")
            correct=count>=threshold
            actual=f"{count} {market[:-1] if count == 1 else market} in total"
        im=Image.open(ROOT/"templates"/("correct.jpg" if correct else "missed.jpg")).convert("RGB")
        if correct:
            fit(im,day.strftime("%d %B %Y").upper(),(350,270,730,314),True,"#140d04",.75)
            fit(im,home,(64,350,380,435),False,condensed=.67)
            fit(im,away,(696,350,1030,435),False,condensed=.67)
            fit(im,f"{a}–{b}",(395,329,685,497),True,condensed=.77)
            fit(im,forecast,(185,912,895,970),False,condensed=.9)
            fit(im,"• "+actual,(475,980,1010,1034),False,condensed=.90)
        else:
            fit(im,home,(59,325,399,416),False,condensed=.67)
            fit(im,away,(714,325,1030,416),False,condensed=.67)
            fit(im,f"{a}–{b}",(425,275,695,495),True,condensed=.77)
            fit(im,forecast,(170,915,910,969),False,condensed=.9)
            fit(im,"MISSED • "+actual,(155,980,925,1035),False,condensed=.9)
    elif kind=="result":
        score=job.get("score")
        if not isinstance(score,list) or len(score)!=2 or any(type(n)!=int or n<0 or n>99 for n in score): raise ValueError("Invalid final score")
        if job.get("final_verified") is not True: raise ValueError("Results require verified final score")
        a,b=score
        breakdown=job.get("breakdown")
        if market not in ("goals","corners","cards") or not isinstance(breakdown,list) or len(breakdown)!=2 or any(type(n)!=int or not 0<=n<=100 for n in breakdown): raise ValueError("Invalid match statistic breakdown")
        count=sum(breakdown)
        im=Image.open(ROOT/"templates/missed.jpg").convert("RGB")
        draw=ImageDraw.Draw(im)
        draw.polygon([(98,116),(1025,116),(984,251),(55,251)],fill="#e6b840",outline="#ffe5a2",width=2)
        fit(im,"FULL-TIME RESULT",(130,135,950,231),True,"#140d04",.76)
        fit(im,day.strftime("%d %B %Y").upper(),(315,263,765,303),True,GOLD,.77)
        fit(im,home,(59,325,399,416),False,condensed=.67)
        fit(im,away,(714,325,1030,416),False,condensed=.67)
        fit(im,f"{a}–{b}",(425,305,695,495),True,condensed=.77)
        draw.polygon([(287,820),(828,820),(800,901),(257,901)],fill="#e6b840",outline="#ffe5a2",width=2)
        fit(im,"MATCH STATISTICS",(300,832,780,889),True,"#140d04",.79)
        fit(im,f"{count} {market} in total",(175,918,905,970),False,condensed=.9)
        fit(im,f"{home} {breakdown[0]}  •  {away} {breakdown[1]}",(105,980,975,1035),False,condensed=.85)
    else: raise ValueError("Invalid kind")
    return im,key

def main():
    jobs=json.loads((ROOT/"jobs.json").read_text(encoding="utf-8"))
    if not isinstance(jobs,list) or len(jobs)>400: raise ValueError("Jobs must be a list of at most 400 items")
    keys=set()
    OUTPUT.mkdir(exist_ok=True)
    for job in jobs:
        im,key=render(job)
        if key in keys: raise ValueError("Duplicate graphic ID: "+key)
        keys.add(key)
        target=OUTPUT/(key+".jpg")
        im.save(target,quality=92,optimize=True,subsampling=0)
        print(target.name)
    (OUTPUT/"index.html").write_text("<!doctype html><title>Bet Vault HQ artwork</title><h1>Bet Vault HQ artwork</h1>",encoding="utf-8")
    (OUTPUT/"_headers").write_text("/*\n  X-Robots-Tag: noindex, nofollow\n  X-Content-Type-Options: nosniff\n",encoding="utf-8")
if __name__=="__main__": main()

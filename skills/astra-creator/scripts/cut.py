#!/usr/bin/env python3
"""Local edit of a single screen recording. Requires system FFmpeg with libass."""
import argparse
import json
import math
import platform
import shutil
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FPS = 30

def run(argv):
    r = subprocess.run(argv, stdin=subprocess.DEVNULL, capture_output=True, encoding="utf-8", errors="replace")
    if r.returncode:
        raise ValueError(r.stderr.strip()[-1500:] or "媒体工具无法执行，请检查输入文件和工具版本")
    return r.stdout

def inspect(path):
    info = json.loads(run(["ffprobe", "-v", "error", "-protocol_whitelist","file,pipe", "-show_streams", "-show_format", "-of","json",str(path)]))
    video = next((s for s in info["streams"] if s["codec_type"] == "video" and not s.get("disposition",{}).get("attached_pic")), None)
    if not video:
        raise ValueError("源文件里没有可用画面。")
    return float(video.get("duration") or info["format"]["duration"]), any(s["codec_type"]=="audio" for s in info["streams"]),video

def timestamp(sec,ass=False):
    rate=100 if ass else 1000
    total=round(sec*rate)
    h,left=divmod(total,rate*3600)
    m,left=divmod(left,rate*60)
    s,ms=divmod(left,rate)
    return (f"{h}:{m:02}:{s:02}.{ms:02}" if ass else f"{h:02}:{m:02}:{s:02},{ms:03}")

def caption(value,limit):
    if not isinstance(value,str) or not value.strip() or len(value)>limit or any(c in value for c in "\n\r{}\\\x00"):
        raise ValueError(f"检查文字，需要 1–{limit} 个普通字符，避免换行和格式命令。")
    return value

def safe_float(value):
    if type(value) not in (float,int) or not math.isfinite(value):
        raise ValueError("起止时间和裁切比例需要填数字。")
    return value

def render(source,plan,out,font):
    if out.exists():
        raise ValueError("输出目录已存在，请换个名字以保留旧版。")
    if not source.is_file() or source.suffix.lower() not in {".mov",".mkv",".mp4",".m4v",".webm"}:
        raise ValueError("请提供本机的一段视频。")
    if not all(shutil.which(t) for t in ("ffprobe","ffmpeg")):
        raise ValueError("需要 FFmpeg 和 ffprobe，详见 references/screen.md。")
    filters=run(["ffmpeg","-v","error","-filters"])
    if " ass " not in filters:
        raise ValueError("需要支持 libass 的 FFmpeg。")
    raw_seconds,has_sound,_ = inspect(source)
    data=json.loads(plan.read_text(encoding="utf-8-sig"))
    title=caption(data["title"],11)
    series=caption(data["series"],28)
    shots=data["shots"]
    if not 1<=len(shots)<=24:
        raise ValueError("只处理 1 到 24 个镜头。")
    font=caption(font,60).replace(",","")
    ass=f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: S,{font},48,&H00FFFFFF,&H00000000,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""
    srt=[]
    args=["ffmpeg","-nostdin","-v","error","-n"]
    graph=[]
    tracks=[]
    frame=0
    for n,shot in enumerate(shots):
        a,b=(safe_float(shot[k]) for k in ("start","end"))
        if a<0 or b>raw_seconds+.002 or b-a<.35:
            raise ValueError(f"第 {n+1} 段时间超出原片或过短。")
        frames=round((b-a)*FPS)
        duration=frames/FPS
        start=frame/FPS
        frame+=frames
        end=frame/FPS
        if end>120:
            raise ValueError("此模板面向两分钟以内的短教程。")
        x,y,w,h=map(safe_float,shot.get("crop",[0,0,1,1]))
        if min(x,y)<0 or min(w,h)<.05 or x+w>1.000001 or y+h>1.000001:
            raise ValueError(f"第 {n+1} 段裁切范围出界。")
        label=caption(shot["label"],16)
        cue=caption(shot["cue"],14)
        note=caption(shot["note"],23)
        def line(text,px,py,size,color,align=7,bold=1):
            return "Dialogue: 0,"+timestamp(start,True)+","+timestamp(end,True)+",S,,0,0,0,," + r"{\an%d\pos(%d,%d)\fs%d\c&H%s&\b%d}"%(align,px,py,size,color,bold)+text+"\n"
        ass+=line(series,60,144,42,"E1CCBA",7,0)+line("%02d / %02d"%(n+1,len(shots)),1020,144,42,"27D9FF",9)
        ass+=line(title,56,231,92 if len(title)<=9 else 82,"FFFFFF")
        ass+=line(label,60,377,52,"27D9FF")+line(cue,54,1403,67 if len(cue)<=13 else 61,"FFFFFF")
        ass+=line(note,60,1525,40,"E1CCBA",7,0)
        srt.append(f"{n+1}\n{timestamp(start)} --> {timestamp(end)}\n{cue}\n{note}\n")
        args+=["-protocol_whitelist","file,pipe","-ss",str(a),"-t",str(duration+.2),"-i",str(source)]
        video=(f"[{n}:v:0]setpts=PTS-STARTPTS,fps={FPS},tpad=stop=-1:stop_mode=clone,trim=end_frame={frames},"
        f"crop=trunc(iw*{w}/2)*2:trunc(ih*{h}/2)*2:iw*{x}:ih*{y},"
        "scale=972:860:force_original_aspect_ratio=decrease:force_divisible_by=2,setsar=1,pad=972:860:(ow-iw)/2:(oh-ih)/2:0x111b2b,"
        "pad=1080:1920:54:478:0x08101c,drawbox=x=60:y=107:w=960:h=7:c=0x273449:t=fill,"
        f"drawbox=x=60:y=107:w={int(960*(n+1)/len(shots))}:h=7:c=0xffd927:t=fill,format=yuv420p[v{n}]")
        graph.append(video)
        if has_sound:
            graph.append(f"[{n}:a:0]asetpts=PTS-STARTPTS,aresample=48000,apad,atrim=duration={duration},afade=in:st=0:d=0.008,afade=out:st={duration-.012}:d=0.012[a{n}]")
        tracks.append(f"[v{n}]"+(f"[a{n}]" if has_sound else ""))
    graph.append("".join(tracks)+f"concat=n={len(shots)}:v=1:a={int(has_sound)}[film]"+("[audio]" if has_sound else ""))
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp)
        (root/"overlay.ass").write_text(ass,encoding="utf-8-sig")
        graph.append("[film]ass=overlay.ass[visible]")
        args+=["-filter_complex",";".join(graph),"-map","[visible]"]
        if has_sound:
            args+=["-map","[audio]","-c:a","aac","-b:a","160k"]
        args+=["-map_metadata","-1","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p","-movflags","+faststart","clip.mp4"]
        status=subprocess.run(args,cwd=root,stdin=subprocess.DEVNULL,stderr=subprocess.PIPE)
        if status.returncode:
            raise ValueError(status.stderr.decode(errors="replace")[-1300:])
        length,sound,v=inspect(root/"clip.mp4")
        if abs(length-frame/FPS)>.06 or sound!=has_sound or (v["width"],v["height"])!=(1080,1920):
            raise ValueError("画幅、音轨或成片时长与预期不符。")
        (root/"captions.srt").write_text("\n".join(srt),encoding="utf-8-sig")
        (root/"lesson.json").write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
        out.mkdir(parents=True,exist_ok=False)
        for file in root.iterdir():
            shutil.copyfile(file,out/file.name)
    print(f"已导出 {out}/clip.mp4，1080 × 1920，{length:.2f} 秒，{len(shots)} 段，"+("保留音轨" if sound else "源片无声，成片无声"))

if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--source",type=Path,default=ROOT/"assets/store-demo.mp4")
    cli.add_argument("--plan",type=Path,default=ROOT/"assets/lesson.json")
    cli.add_argument("--out",type=Path,required=True)
    cli.add_argument("--font",default={"Darwin":"PingFang SC","Windows":"Microsoft YaHei"}.get(platform.system(),"Noto Sans CJK SC"))
    opts=cli.parse_args()
    if opts.source.resolve()!=(ROOT/"assets/store-demo.mp4").resolve() and opts.plan.resolve()==(ROOT/"assets/lesson.json").resolve():
        cli.error("使用自有素材时，先按实际画面准备独立的 --plan 方案。")
    try:
        render(opts.source.resolve(),opts.plan.resolve(),opts.out.resolve(),opts.font)
    except (ValueError,OSError,KeyError,TypeError) as err:
        cli.error(str(err))

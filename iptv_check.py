#!/usr/bin/env python3
"""Check IPTV m3u streams: reachable, playlist type, segment fetch.
Stdlib only. Usage: python3 iptv_check.py list.m3u [--limit N] [--timeout S]
"""
import argparse, re, sys, urllib.request, urllib.error
UA={"User-Agent":"Mozilla/5.0 iptv-check/0.1"}
def fetch(url,timeout,limit=65536):
    req=urllib.request.Request(url,headers=UA)
    with urllib.request.urlopen(req,timeout=timeout) as r:
        return r.status, r.headers.get_content_type(), r.read(limit)
def parse(text):
    name=""; out=[]
    for line in text.splitlines():
        line=line.strip()
        if line.startswith("#EXTINF"):
            name=line.rsplit(",",1)[-1].strip()
        elif line and not line.startswith("#"):
            out.append((name or line[:40],line)); name=""
    return out
def check(name,url,timeout):
    try:
        st,ct,body=fetch(url,timeout)
    except Exception as e:
        return name,"FAIL",str(e)[:60]
    text=body.decode("utf-8","ignore")
    if "#EXTM3U" in text or ".ts" in text or ".m4s" in text:
        seg=[l.strip() for l in text.splitlines() if l.strip() and not l.startswith("#")]
        if seg:
            from urllib.parse import urljoin
            try:
                s2,_,b2=fetch(urljoin(url,seg[0]),timeout,8192)
                return name,"OK",f"playlist+segment {s2} {len(b2)}B"
            except Exception as e:
                return name,"WARN",f"playlist ok, segment fail {str(e)[:40]}"
        return name,"WARN","playlist empty"
    return name,"OK",f"{st} {ct} {len(body)}B"
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("source"); ap.add_argument("--limit",type=int,default=20); ap.add_argument("--timeout",type=float,default=8)
    a=ap.parse_args()
    if a.source.startswith("http"):
        _,_,body=fetch(a.source,a.timeout,1<<20); text=body.decode("utf-8","ignore")
    else:
        text=open(a.source,encoding="utf-8",errors="ignore").read()
    items=parse(text)[:a.limit]
    ok=0
    for name,url in items:
        n,s,d=check(name,url,a.timeout); ok+=s=="OK"; print(f"{s:4} {n[:30]:30} {d}")
    print(f"\n{ok}/{len(items)} OK")
if __name__=="__main__": main()

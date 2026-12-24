#!/usr/bin/env python3
"""合并多个公开 IPTV 列表为一份 M3U（去重、分组、可选校验）。"""
import re, ssl, json, sys, time, urllib.request, concurrent.futures
from collections import OrderedDict, Counter

CTX = ssl.create_default_context(); CTX.check_hostname = False; CTX.verify_mode = ssl.CERT_NONE
UA = {'User-Agent': 'Mozilla/5.0 (Linux; Android 13) AppleWebKit/537.36 Chrome/120 Safari/537.36'}

SOURCES = [
    ("guovin/iptv-api", "https://raw.githubusercontent.com/guovin/iptv-api/gd/output/result.m3u"),
    ("guovin/iptv-api-cdn", "https://cdn.jsdelivr.net/gh/guovin/iptv-api@gd/output/result.m3u"),
    ("Titancar98/hk-iptv", "https://raw.githubusercontent.com/Titancar98/hk-iptv/main/playlist.m3u"),
    ("iptv-org/hk", "https://iptv-org.github.io/iptv/countries/hk.m3u"),
    ("iptv-org/mo", "https://iptv-org.github.io/iptv/countries/mo.m3u"),
    ("iptv-org/tw", "https://iptv-org.github.io/iptv/countries/tw.m3u"),
    ("iptv-org/cn", "https://iptv-org.github.io/iptv/countries/cn.m3u"),
]

def fetch(url, timeout=40, tries=3):
    last = None
    for i in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout, context=CTX)
            return r.read().decode('utf-8', 'replace')
        except Exception as e:
            last = e; time.sleep(1.5)
    print(f'  ! fetch failed {url}: {type(last).__name__}', file=sys.stderr)
    return None

EXTINF = re.compile(r'^#EXTINF')
def parse(text, fallback_group):
    entries = []
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    i = 0
    while i < len(lines):
        if not EXTINF.match(lines[i]):
            i += 1; continue
        line = lines[i]
        # 头部属性 + 频道名
        name = line.rsplit(',', 1)[-1].strip() if ',' in line else ''
        attrs = dict(re.findall(r'([a-zA-Z-]+)="([^"]*)"', line))
        group = attrs.get('group-title') or fallback_group
        url = None
        j = i + 1
        while j < len(lines) and lines[j].startswith('#'):
            if lines[j].startswith('#EXTVLCOPT') or lines[j].startswith('#KODIPROP'):
                pass
            j += 1
        if j < len(lines) and not lines[j].startswith('#'):
            url = lines[j].strip()
            i = j + 1
        else:
            i += 1
        if url and url.lower().startswith(('http://', 'https://', 'rtmp://')):
            entries.append({'name': name, 'url': url, 'group': group, 'attrs': attrs})
    return entries

def normalize_group(name, src):
    g = (name or '').strip()
    if not g:
        if src.startswith('iptv-org/hk') or src.startswith('iptv-org/mo') or src.startswith('iptv-org/tw'):
            return '🌊 港澳台频道'
        return '📡 国内频道'
    if re.search(r'港|澳|台', g): return '🌊 港澳台频道'
    if re.search(r'央视|央视频道', g): return '📺 央视频道'
    if re.search(r'卫视', g): return '📡 卫视频道'
    if re.search(r'体育', g): return '🏀 体育频道'
    if re.search(r'电影', g): return '🎬 电影频道'
    if re.search(r'动画', g): return '🪁 动画频道'
    if re.search(r'音乐', g): return '🎵 音乐频道'
    if re.search(r'广东|浙江|江苏|上海|北京|河南|河北|山东|湖南|湖北|安徽|福建|四川|辽宁|吉林|黑龙江|山西|陕西|甘肃|青海|宁夏|新疆|西藏|云南|贵州|广西|海南|江西', g):
        return '🏙️ 地方频道'
    return g

def main(out_path, verify=False):
    all_entries = []
    for src, url in SOURCES:
        text = fetch(url)
        if not text:
            continue
        entries = parse(text, '')
        for e in entries:
            e['group'] = normalize_group(e['group'], src)
            e['src'] = src
        all_entries += entries
        print(f'  {src}: {len(entries)} entries')

    # 去重：同 URL 只保留一次；同名同组保留首条
    seen_url, seen_key = set(), set()
    merged = []
    for e in all_entries:
        url = e['url'].strip()
        if url in seen_url:
            continue
        key = (e['group'], re.sub(r'\s+', ' ', e['name']).strip())
        if key in seen_key:
            continue
        seen_url.add(url); seen_key.add(key)
        merged.append(e)

    group_order = ['📺 央视频道', '🌊 港澳台频道', '📡 卫视频道', '🏀 体育频道', '🎬 电影频道',
                   '🪁 动画频道', '🎵 音乐频道', '🏙️ 地方频道']
    groups = OrderedDict((g, []) for g in group_order)
    for e in merged:
        groups.setdefault(e['group'], []).append(e)

    def dump(entries, path):
        lines = ['#EXTM3U']
        for e in entries:
            lines.append(f'#EXTINF:-1 group-title="{e["group"]}",{e["name"]}')
            lines.append(e['url'])
        open(path, 'w', encoding='utf-8').write('\n'.join(lines) + '\n')

    dump([e for g in groups.values() for e in g], out_path)
    print(f'merged: {len(merged)} channels, {sum(len(v) for v in groups.values())} grouped')
    for g, v in groups.items():
        if v: print(f'  {g}: {len(v)}')

if __name__ == '__main__':
    main(sys.argv[1] if len(sys.argv) > 1 else '/sdcard/Download/DSH-Go/iptv/merged.m3u')

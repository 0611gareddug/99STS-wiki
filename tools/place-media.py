# 미디어를 관련 설명 밑으로 옮기고 '미디어' 칸과 사진 접기를 없앤다 (일회성 정리 스크립트)
import re, sys, glob
PLACE = {
 'vernon': {'Vernon.webp':'== 외형 ==','Vernondesign.webp':'== 외형 ==','Stuff.webp':'== 외형 =='},
 'emory': {'Emory.webp':'== 외형 ==','Unwind.mp3':'=== Unwind (Q) ==='},
 'bloom-eye': {'Bloomy_Modified.webp':'== 개요 ==','BloomEye-VineGrapple.gif':'=== Vine Grapple (Q, 사냥 중) ===',
   'BloomEye-BloomImplant.gif':'=== Full Blossom (E, 사냥 중) ===','BloomEye-ButterflyBlossom.gif':'=== Full Blossom (E, 사냥 중) ===',
   'BloomEye-RawPoison.gif':'=== Full Blossom (E, 사냥 중) ===','Bloomeyerender.webp':'== 외형 ==','BloomEyeConcept.webp':'== 외형 ==',
   'FirstoldBloomEyeren.webp':'== 외형 ==','BloomEyeRefSheet.webp':'== 외형 =='},
 'upcoming-killers': {'LostKnight.webp':'== Lost Knight (로스트 나이트) ==','Lost_knight.webp':'== Lost Knight (로스트 나이트) ==',
   'Harvester.webp':'== Harvester (하베스터) ==','Harvesterdesign.webp':'== Harvester (하베스터) ==',
   'DarkProphet.webp':'== Dark Prophet (다크 프로펫) ==','ProphetDesign.webp':'== Dark Prophet (다크 프로펫) ==','Knell.webp':'== Knell (넬) =='},
 'rules': {'Timer_words.webp':'== 타이머 ==','Locked_Abilities.webp':'== 진행 =='},
 'roleswap': {'*':'== 개요 =='},
 'lore': {'Resolver.webp':'=== Resolver ===','ResolverRender.webp':'=== Resolver ===','Resolver_Text_Box.webp':'=== Resolver ===','Twilight.webp':'=== Shopkeeper (쇼프키퍼) ==='},
 'cosmetics': {'*':'== 이모트 =='},
 'slam': {'Slam.webp':'== 개요 ==','Annihilate.webp':'== 기타 =='},
 'rocket': {'*':'== 개요 =='}, 'quack': {'*':'== 개요 =='}, 'shine': {'*':'== 개요 =='},
 'remedy': {'*':'== 개요 =='}, 'dart': {'*':'== 개요 =='},
 'murmur': {'Murmur.webp':'== 개요 ==','MurmurBlock.mp4':'== 사용법 ==','ost-emory-murmur-lms.mp3':'== 기타 =='},
 'tracker': {'Tracker.webp':'== 개요 ==','TrackerTag.mp4':'=== Tag (쿨타임 25초) ===','ost-vernon-tracker-lms.mp3':'== 기타 ==','ost-vernon-tracker-roleswap.mp3':'== 기타 =='},
 'destruct': {'Destruct.webp':'== 개요 ==','Demolish__Roleswap.webp':'== 기타 =='},
 'gulp': {'Gulp.webp':'== 개요 ==','GulpAbility.webp':'== 사용법 ==','GulpSkill.webp':'== 사용법 =='},
}
CAP = {'BloomEye-BloomImplant.gif':'Bloom Implant (이전 버전 스킬)','BloomEye-ButterflyBlossom.gif':'Butterfly Blossom (이전 버전 스킬)','BloomEye-RawPoison.gif':'Raw Poison (이전 버전 스킬)'}
MED = re.compile(r'^\{\{미디어 ([^ |]+)\s*\|\s*(.*)\}\}$')

def fix(pid, text):
    lines = text.split('\n')
    # 1) '== 미디어 ==' 칸에서 미디어 줄을 꺼내고 칸을 지운다
    out, moved, i = [], [], 0
    while i < len(lines):
        if lines[i].strip() == '== 미디어 ==':
            i += 1
            while i < len(lines) and not lines[i].startswith('=='):
                m = MED.match(lines[i].strip())
                if m: moved.append(m)
                i += 1
            while out and out[-1].strip() == '': out.pop()
            if i < len(lines): out.append('')
            continue
        out.append(lines[i]); i += 1
    # 2) 사진만 담은 접기({{{접기 사진 보기 ...}}})는 펼친다
    res, i = [], 0
    while i < len(out):
        if out[i].startswith('{{{접기') and ('사진' in out[i] or '미디어' in out[i]):
            j = i + 1; inner = []
            while j < len(out) and out[j].strip() != '}}}': inner.append(out[j]); j += 1
            if all(MED.match(x.strip()) or not x.strip() for x in inner):
                res.extend(x for x in inner if x.strip()); i = j + 1; continue
        res.append(out[i]); i += 1
    lines = res
    # 3) 꺼낸 미디어를 정한 문단의 끝에 넣는다
    place = PLACE.get(pid, {})
    groups = {}
    for m in moved:
        f = m.group(1); head = place.get(f) or place.get('*')
        if not head: sys.exit(f'{pid}: {f} 자리 없음')
        groups.setdefault(head, []).append('{{미디어 %s | %s}}' % (f, CAP.get(f, m.group(2).strip())))
    for head, items in groups.items():
        k = next((n for n, l in enumerate(lines) if l.strip() == head), None)
        if k is None: sys.exit(f'{pid}: 제목 없음 {head}')
        e = k + 1
        while e < len(lines) and not lines[e].startswith('=='): e += 1
        while e > k + 1 and lines[e - 1].strip() == '': e -= 1
        lines[e:e] = items
    body = '\n'.join(lines).strip('\n')
    return '\n' + body + '\n\n'

for path in sorted(glob.glob('content/*.wiki')):
    s = open(path, encoding='utf8').read()
    parts = re.split(r'^(<<<page [a-z0-9-]+>>>)\s*$', s, flags=re.M)
    for n in range(1, len(parts), 2):
        pid = parts[n][8:-3]
        parts[n + 1] = fix(pid, parts[n + 1])
    open(path, 'w', encoding='utf8').write(''.join(parts).rstrip('\n') + '\n')
print('완료')

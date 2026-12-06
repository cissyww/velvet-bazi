#!/usr/bin/env python3
"""八字排盘与流日事实脚本。只输出可追溯的计算事实，不做解读。
依赖：pip install lunar-python
用法：
  python3 bazi_calc.py chart --date 1990-01-01 --time 14:30 --sex F [--tz 8] [--lon 116.4]
  python3 bazi_calc.py period --chart "小白:丙申 癸巳 庚戌" --chart "我:甲子 丙寅 戊辰 庚申" --start 2026-12-01 --days 7
  python3 bazi_calc.py period ... --months 3     # 按流月列出（每月一行）
  python3 bazi_calc.py strength --chart "我:甲子 丙寅 戊辰 庚申"   # 只有四柱时的强弱打分
"""
import argparse, datetime as dt
from lunar_python import Solar

G = "甲乙丙丁戊己庚辛壬癸"; Z = "子丑寅卯辰巳午未申酉戌亥"
WX_G = "木木火火土土金金水水"; WX_Z = "水土木木土火火土金金土水"
HIDE = {"子":"癸","丑":"己癸辛","寅":"甲丙戊","卯":"乙","辰":"戊乙癸","巳":"丙庚戊",
        "午":"丁己","未":"己丁乙","申":"庚壬戊","酉":"辛","戌":"戊辛丁","亥":"壬甲"}
SHENG = {"木":"火","火":"土","土":"金","金":"水","水":"木"}
KE = {"木":"土","土":"水","水":"火","火":"金","金":"木"}
CS = ["长生","沐浴","冠带","临官","帝旺","衰","病","死","墓","绝","胎","养"]
CS_START = {"甲":"亥","丙":"寅","戊":"寅","庚":"巳","壬":"申","乙":"午","丁":"酉","己":"酉","辛":"子","癸":"卯"}
GAN_HE = {frozenset("甲己"):"合土",frozenset("乙庚"):"合金",frozenset("丙辛"):"合水",frozenset("丁壬"):"合木",frozenset("戊癸"):"合火"}
GAN_CHONG = {frozenset(p) for p in ["甲庚","乙辛","丙壬","丁癸"]}
LIUHE = {frozenset(p):n for p,n in [("子丑","合土"),("寅亥","合木"),("卯戌","合火"),("辰酉","合金"),("巳申","合水"),("午未","合")]}
CHONG = {frozenset(p) for p in ["子午","丑未","寅申","卯酉","辰戌","巳亥"]}
HAI = {frozenset(p) for p in ["子未","丑午","寅巳","卯辰","申亥","酉戌"]}
PO = {frozenset(p) for p in ["子酉","卯午","辰丑","未戌","寅亥","巳申"]}
XING = {frozenset(p) for p in ["寅巳","巳申","申寅","丑戌","戌未","未丑","子卯"]}
SELF_XING = set("辰午酉亥")
SANHE = [("申子辰","水"),("亥卯未","木"),("寅午戌","火"),("巳酉丑","金")]
SANHUI = [("寅卯辰","木"),("巳午未","火"),("申酉戌","金"),("亥子丑","水")]

def wx(c): return WX_G[G.index(c)] if c in G else WX_Z[Z.index(c)]
def yang(c): return (G.index(c) if c in G else Z.index(c)) % 2 == 0

def shishen(dm, c):
    """日主 dm 看字 c 的十神；地支按本气。"""
    if c in Z: c = HIDE[c][0]
    a, b, same = wx(dm), wx(c), yang(dm) == yang(c)
    if a == b: return "比肩" if same else "劫财"
    if SHENG[a] == b: return "食神" if same else "伤官"
    if KE[a] == b: return "偏财" if same else "正财"
    if KE[b] == a: return "七杀" if same else "正官"
    return "偏印" if same else "正印"

def changsheng(dm, zhi):
    s = Z.index(CS_START[dm]); i = Z.index(zhi)
    return CS[(i - s) % 12] if yang(dm) else CS[(s - i) % 12]

def kongwang(gz):
    s, b = G.index(gz[0]), Z.index(gz[1]); head = (b - s) % 12
    return Z[(head + 10) % 12] + Z[(head + 11) % 12]

SUPPORT = {"比肩", "劫财", "正印", "偏印"}

def strength(ps):
    """强弱打分（辅助，不替代判断）。天干各 1.0；地支藏干 本气 1.0、中气 0.5、余气 0.25；
    月支藏干再乘 1.5；日干本身不计。生扶 = 印 + 比劫，损耗 = 食伤 + 财 + 官杀。"""
    dm = ps[2][0]; sup = drain = 0.0
    for i, p in enumerate(ps):
        items = [] if i == 2 else [(p[0], 1.0)]
        items += [(h, (1.0, 0.5, 0.25)[j] * (1.5 if i == 1 else 1.0)) for j, h in enumerate(HIDE[p[1]])]
        for c, w in items:
            if shishen(dm, c) in SUPPORT: sup += w
            else: drain += w
    pct = round(sup / (sup + drain) * 100)
    label = ("极弱，考虑从弱" if pct < 20 else "偏弱" if pct < 40 else "中和" if pct <= 60
             else "偏旺" if pct <= 80 else "极旺，考虑从强")
    month_main = HIDE[ps[1][1]][0]
    deling = shishen(dm, month_main) in SUPPORT
    return sup, drain, pct, label, deling

def strength_line(ps):
    sup, drain, pct, label, deling = strength(ps)
    return (f"强弱打分（辅助参考）：生扶 {sup:g}，损耗 {drain:g}，生扶占 {pct}%，{label}；"
            f"月令{'得令' if deling else '不得令'}（月支本气 {HIDE[ps[1][1]][0]}）")

def zhi_rel(a, b):
    p, out = frozenset((a, b)), []
    if a == b: out.append("自刑" if a in SELF_XING else "同支")
    if p in LIUHE: out.append("六" + LIUHE[p])
    if p in CHONG: out.append("冲")
    if p in XING: out.append("刑")
    if p in HAI: out.append("害")
    if p in PO: out.append("破")
    for trio, e in SANHE:
        if a != b and a in trio and b in trio:
            out.append(f"半合{e}" if trio[1] in (a, b) else f"拱{e}")
    return out

def gan_rel(a, b):
    p = frozenset((a, b))
    if p in GAN_HE: return [GAN_HE[p]]
    if p in GAN_CHONG: return ["冲"]
    return []

def full_groups(new, zhis):
    """new 加入后与已有地支凑成完整三合或三会。"""
    hits = []
    for trio, e in SANHE + SANHUI:
        kind = "三合" if (trio, e) in SANHE else "三会"
        if new in trio and all(x in zhis + [new] for x in trio):
            hits.append(f"{kind}{e}局({trio})")
    return hits

def parse_chart(s):
    name, _, p = s.partition(":")
    ps = [x for x in p.split() if x and x != "X" and len(x) == 2]
    return name, ps

def pillars_of(date):
    l = Solar.fromYmdHms(date.year, date.month, date.day, 12, 0, 0).getLunar()
    return l.getYearInGanZhiByLiChun(), l.getMonthInGanZhiExact(), l.getDayInGanZhiExact(), l

def describe(gz, label, name, ps, others):
    dm = ps[2][0]; natal_z = [p[1] for p in ps]; natal_g = [p[0] for p in ps]
    pos = ["年", "月", "日", "时"]; notes = []
    for i, p in enumerate(ps):
        if gz == p: notes.append(f"伏吟{pos[i]}柱")
        if frozenset((gz[0], p[0])) in GAN_CHONG and frozenset((gz[1], p[1])) in CHONG:
            notes.append(f"天克地冲{pos[i]}柱")
        for r in gan_rel(gz[0], natal_g[i]): notes.append(f"{gz[0]}{natal_g[i]}{r}({pos[i]}干)")
        for r in zhi_rel(gz[1], natal_z[i]): notes.append(f"{gz[1]}{natal_z[i]}{r}({pos[i]}支)")
    for tag, o in others:
        for r in gan_rel(gz[0], o[0]): notes.append(f"{gz[0]}{o[0]}{r}({tag})")
        for r in zhi_rel(gz[1], o[1]): notes.append(f"{gz[1]}{o[1]}{r}({tag})")
    notes += full_groups(gz[1], natal_z + [o[1] for _, o in others])
    if gz[1] in kongwang(ps[2]): notes.append("落日空")
    tg = f"{shishen(dm, gz[0])}/{shishen(dm, gz[1])}"
    return f"| {label} | {gz} | {tg} | {changsheng(dm, gz[1])} | {'；'.join(notes) or '无'} |"

def cmd_period(a):
    charts = [parse_chart(c) for c in a.chart]
    start = dt.date.fromisoformat(a.start)
    for name, ps in charts:
        print(f"\n## {name}：{' '.join(ps)}（日主 {ps[2][0]}{wx(ps[2][0])}，日空 {kongwang(ps[2])}）")
        if len(ps) < 4: print("注意：没有时柱，凡涉及时柱的判断都不做。")
        if a.months:
            print("| 月份 | 流月 | 十神(干/支本气) | 日主长生 | 与原局及岁运的关系 |\n|---|---|---|---|---|")
            d = start.replace(day=15)
            for _ in range(a.months):
                y, m, _, l = pillars_of(d)
                jie = l.getPrevJie()
                print(describe(m, f"{jie.getName()} {jie.getSolar().toYmd()} 起", name, ps, [("流年", y)]))
                d = (d.replace(day=1) + dt.timedelta(days=32)).replace(day=15)
        else:
            y, m, _, _ = pillars_of(start)
            print(f"流年 {y}：{describe(y,'流年',name,ps,[]).split('|')[5].strip()}")
            print(f"流月 {m}（到下一个节气前）：{describe(m,'流月',name,ps,[('流年', y)]).split('|')[5].strip()}")
            print("| 日期 | 流日 | 十神(干/支本气) | 日主长生 | 与原局及岁运的关系 |\n|---|---|---|---|---|")
            for i in range(a.days):
                d = start + dt.timedelta(days=i)
                y, m, day, l = pillars_of(d)
                jq = l.getJieQi()
                label = f"{d:%m-%d} {'一二三四五六日'[d.weekday()]}" + (f" ({jq})" if jq else "")
                print(describe(day, label, name, ps, [('流年', y), ('流月', m)]))
    print("\n说明：节气交接以北京时间计；流日按当地日期取；关系只列事实，不含喜忌判断。")

def cmd_chart(a):
    d = dt.datetime.fromisoformat(f"{a.date}T{a.time or '12:00'}")
    bj = d + dt.timedelta(hours=8 - a.tz)                  # 年、月柱按节气的绝对时刻比较
    local = d + dt.timedelta(minutes=((a.lon - a.tz * 15) * 4) if a.lon is not None else 0)
    lb = Solar.fromYmdHms(bj.year, bj.month, bj.day, bj.hour, bj.minute, 0).getLunar()
    ll = Solar.fromYmdHms(local.year, local.month, local.day, local.hour, local.minute, 0).getLunar()
    eb, el = lb.getEightChar(), ll.getEightChar()
    ps = [eb.getYear(), eb.getMonth(), el.getDay()] + ([el.getTime()] if a.time else [])
    dm = ps[2][0]
    print(f"四柱：{' '.join(ps)}" + ("" if a.time else "（无时辰，只排三柱）"))
    if a.lon is not None: print(f"真太阳时（仅经度校正）：{local:%Y-%m-%d %H:%M}")
    print("| 柱 | 干支 | 天干十神 | 藏干(十神) | 日主在此支 |\n|---|---|---|---|---|")
    for n, p in zip("年月日时", ps):
        hid = "、".join(f"{h}({shishen(dm, h)})" for h in HIDE[p[1]])
        print(f"| {n} | {p} | {'日主' if n == '日' else shishen(dm, p[0])} | {hid} | {changsheng(dm, p[1])} |")
    print(f"日空：{kongwang(ps[2])}")
    print(strength_line(ps))
    rels = []
    for i in range(len(ps)):
        for j in range(i + 1, len(ps)):
            rels += [f"{'年月日时'[i]}{'年月日时'[j]} {ps[i][0]}{ps[j][0]}{r}" for r in gan_rel(ps[i][0], ps[j][0])]
            rels += [f"{'年月日时'[i]}{'年月日时'[j]} {ps[i][1]}{ps[j][1]}{r}" for r in zhi_rel(ps[i][1], ps[j][1])]
    print("原局干支关系：" + ("；".join(rels) or "无"))
    prev, nxt = lb.getPrevJie(), lb.getNextJie()
    for jq in (prev, nxt):
        t = dt.datetime.fromisoformat(jq.getSolar().toYmdHms().replace(" ", "T"))
        if abs((t - bj).total_seconds()) < 86400 * 1.5:
            print(f"警告：出生离 {jq.getName()}（北京时间 {t:%Y-%m-%d %H:%M}）不到 36 小时，核对月柱/年柱。")
    if a.time:
        mins = local.hour * 60 + local.minute
        edge = min(abs(mins - b) for b in range(-60, 1500, 120))  # 时辰交界在奇数整点
        if edge <= 20: print(f"警告：离时辰交界只有 {edge} 分钟，两个时柱都排出来对照。")
    if a.sex:
        yun = eb.getYun(1 if a.sex.upper() == "M" else 0)
        print(f"起运：出生后 {yun.getStartYear()} 年 {yun.getStartMonth()} 个月 {yun.getStartDay()} 天，{'顺' if yun.isForward() else '逆'}排")
        print("| 大运 | 起始年 | 起始虚岁 | 天干十神 | 日主长生 |\n|---|---|---|---|---|")
        for dy in yun.getDaYun()[1:10]:
            gz = dy.getGanZhi()
            print(f"| {gz} | {dy.getStartYear()} | {dy.getStartAge()} | {shishen(dm, gz[0])} | {changsheng(dm, gz[1])} |")

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("chart"); c.add_argument("--date", required=True); c.add_argument("--time")
    c.add_argument("--sex"); c.add_argument("--tz", type=float, default=8); c.add_argument("--lon", type=float)
    p = sp.add_parser("period"); p.add_argument("--chart", action="append", required=True)
    p.add_argument("--start", default=dt.date.today().isoformat()); p.add_argument("--days", type=int, default=7)
    p.add_argument("--months", type=int, default=0)
    s = sp.add_parser("strength"); s.add_argument("--chart", action="append", required=True)
    a = ap.parse_args()
    if a.cmd == "chart": cmd_chart(a)
    elif a.cmd == "period": cmd_period(a)
    else:
        for name, ps in (parse_chart(c) for c in a.chart):
            print(f"{name}：{' '.join(ps)}　{strength_line(ps)}")

"""Run: python3 tests/test_bazi_calc.py"""
import datetime as dt, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))
import bazi_calc as b  # noqa: E402

def test_known_days():
    assert b.pillars_of(dt.date(2000, 1, 1))[2] == "戊午"
    assert b.pillars_of(dt.date(2026, 12, 1))[2] == "己酉"

def test_lichun_boundary():
    assert b.pillars_of(dt.date(2026, 2, 3))[0] == "乙巳"
    assert b.pillars_of(dt.date(2026, 2, 5))[0] == "丙午"

def test_shishen():
    assert b.shishen("庚", "丙") == "七杀"
    assert b.shishen("庚", "癸") == "伤官"
    assert b.shishen("庚", "巳") == "七杀"   # 地支按本气 丙
    assert b.shishen("戊", "乙") == "正官"

def test_changsheng_and_kong():
    assert b.changsheng("庚", "巳") == "长生"
    assert b.changsheng("乙", "午") == "长生"
    assert b.changsheng("乙", "巳") == "沐浴"
    assert b.kongwang("庚戌") == "寅卯"
    assert b.kongwang("甲子") == "戌亥"

def test_relations():
    assert "六合水" in b.zhi_rel("巳", "申") and "刑" in b.zhi_rel("巳", "申")
    assert "冲" in b.zhi_rel("子", "午")
    assert b.gan_rel("乙", "庚") == ["合金"]
    assert b.full_groups("酉", ["申", "戌"]) == ["三会金局(申酉戌)"]

def test_cli_three_pillars():
    out = subprocess.run([sys.executable, os.path.join(HERE, "..", "scripts", "bazi_calc.py"),
                          "chart", "--date", "2016-05-28"], capture_output=True, text=True).stdout
    assert "丙申 癸巳 庚戌" in out

def test_strength_golden():
    # 虚构示例盘，数字写进 references/xiji-method.md 的示例，改打分规则时两处一起改
    sup, drain, pct, label, deling = b.strength(["甲子", "丙寅", "戊辰", "庚申"])
    assert (sup, drain, pct, label, deling) == (3.375, 6.75, 33, "偏弱", False)
    sup, drain, pct, label, deling = b.strength(["丙申", "癸巳", "庚戌"])  # 三柱也能算
    assert pct == 48 and label == "中和"

def test_cli_strength():
    out = subprocess.run([sys.executable, os.path.join(HERE, "..", "scripts", "bazi_calc.py"),
                          "strength", "--chart", "示例:甲子 丙寅 戊辰 庚申"], capture_output=True, text=True).stdout
    assert "生扶占 33%" in out and "偏弱" in out

def test_appendix_matches_script():
    # SKILL.md 附录 B 必须和 scripts/bazi_calc.py 一字不差
    skill = open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8").read()
    code = skill.split("```python\n", 1)[1].split("\n```", 1)[0]
    script = open(os.path.join(HERE, "..", "scripts", "bazi_calc.py"), encoding="utf-8").read().rstrip("\n")
    assert code == script

if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); print("ok", name)

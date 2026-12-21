#!/usr/bin/env python3
"""finance-question-rewrite 结构自检：可重复运行，验证文件齐备与规则口径。

用法：
    python scripts/selftest.py
    python scripts/selftest.py --zip <分发包路径>

检查范围：文件齐备、版本与修订记录、量表 15 级与硬性要求、样例数量与六步、
术语库笔误、脚本输出口径、骨架包状态、数据模块与作业文档、编译缓存与分发包洁净度。
本脚本只做结构与口径检查，**不验证语义判断准确率**；语义验证见
references/40-blind-test.md 的人工盲测。
退出码 0 表示全部通过，1 表示存在失败项。
"""
import argparse
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REF = ROOT / "references"

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))


def read(path):
    return path.read_text(encoding="utf-8")


def main():
    ap = argparse.ArgumentParser(description="skill 结构自检")
    ap.add_argument("--zip", help="待检查的分发包 zip 路径")
    args = ap.parse_args()

    # 1. 文件齐备
    required = [
        "SKILL.md",
        "README.md",
        "references/00-diagnosis-rubric.md",
        "references/10-fidelity-checklist.md",
        "references/20-rewrite-patterns.md",
        "references/30-worked-examples.md",
        "references/40-blind-test.md",
        "references/domains/投资银行.md",
        "references/domains/公司金融.md",
        "references/domains/投资学.md",
        "references/domains/保险.md",
        "references/domains/商业银行.md",
        "references/domains/国际金融.md",
        "references/domains/金融工程.md",
        "scripts/term_density.py",
        "scripts/fidelity_check.py",
        "scripts/selftest.py",
        "scripts/data_tools.py",
        "scripts/validate_data.py",
        "references/70-compliance-checklist.md",
        "data/README.md",
        "data/data_dictionary.md",
        "data/leading_firms_panel.csv",
        "data/mna_events.csv",
        "docs/00-制作说明与心路历程.md",
        "docs/01-主题与why.md",
        "docs/02-skill调用与制作流程.md",
        "docs/03-与行业No1的差距.md",
        "docs/04-持续改进记录.md",
    ]
    missing = [f for f in required if not (ROOT / f).is_file()]
    check("文件齐备（29 项）", not missing, "缺失：" + "、".join(missing) if missing else "")

    skill = read(ROOT / "SKILL.md") if (ROOT / "SKILL.md").is_file() else ""
    rubric = read(REF / "00-diagnosis-rubric.md") if (REF / "00-diagnosis-rubric.md").is_file() else ""
    examples = read(REF / "30-worked-examples.md") if (REF / "30-worked-examples.md").is_file() else ""
    term = read(ROOT / "scripts/term_density.py") if (ROOT / "scripts/term_density.py").is_file() else ""

    # 2. 版本与修订记录
    check("SKILL.md 含 version", bool(re.search(r"^version:\s*\d+\.\d+\.\d+", skill, re.M)))
    check("SKILL.md 含修订记录", "## 修订记录" in skill and "2.1.0" in skill)

    # 3. 量表 15 级与硬性要求
    n_light = len(re.findall(r"^### 轻度：", rubric, re.M))
    n_mid = len(re.findall(r"^### 中度：", rubric, re.M))
    n_heavy = len(re.findall(r"^### 重度：", rubric, re.M))
    check("量表 15 级（轻/中/重各 5）", (n_light, n_mid, n_heavy) == (5, 5, 5),
          f"实得 轻{n_light}/中{n_mid}/重{n_heavy}")
    check("硬性要求 4 条", len(re.findall(r"^\d\. ", rubric.split("**硬性要求**")[-1].split("---")[0], re.M)) == 4)
    order_block = rubric.split("## 多维度命中的主次排序")[-1]
    check("主次排序 6 条", len(re.findall(r"^\d\. ", order_block, re.M)) == 6)

    # 4. 1.1.0 新增规则
    check("多领域命中裁定规则", "多领域同时命中时的裁定规则" in skill)
    check("保底规则启用骨架包", "已有对应骨架包" in skill and "待扩展" in skill)
    check("耦合边界第 6 条", "犹豫抬高的级别不参与主维度竞争" in rubric)
    check("通行表述查证顺序", "查证顺序（适用例外前必做）" in rubric and "示例白名单" in rubric)
    check("空案例调用词变体", "调用词变体" in rubric and "结合我国实际" in rubric)
    check("脚本边界已同步为无等级口径", "不设任何等级，不参与定级" in rubric and "术语密度评级" not in rubric)

    # 5. 样例：五道，每道六步
    heads = re.findall(r"^## 样例([一二三四五])", examples, re.M)
    check("五道完整样例", heads == ["一", "二", "三", "四", "五"], f"实得 {heads}")
    check("样例库标题与数量一致", "五道原题" in examples and "五道样例" in examples)
    check("盲测记录含五题", len(re.findall(r"^## 第 \d 题", read(REF / "40-blind-test.md"), re.M)) == 5)
    blocks = re.split(r"^## 样例[一二三四五]", examples, flags=re.M)[1:]
    steps_ok = all(all(f"**步骤{i}" in b for i in range(1, 7)) for b in blocks) if len(blocks) == 5 else False
    check("每道样例均含六步", steps_ok)
    check("新增公司金融与投资学样例", "（公司金融）" in examples and "（投资学）" in examples)

    # 6. 领域包状态与时效标注
    skeletons = ["保险", "商业银行", "国际金融", "金融工程"]
    check("四个骨架包均标注待扩展",
          all("骨架包（待扩展）" in read(REF / "domains" / f"{s}.md")
              and "未经实测验证" in read(REF / "domains" / f"{s}.md")
              for s in skeletons))
    check("领域包数值时效标注",
          "来源与时效" in read(REF / "domains" / "投资银行.md")
          and "来源与时效" in read(REF / "domains" / "公司金融.md"))

    # 7. 术语库笔误与输出口径
    check("术语库笔误已修", '"DCs"' not in term and '" NPV"' not in term)
    check("脚本不设等级", "def rate(" not in term and "不设等级" in term)
    check("脚本含未解释术语清单输出", "未解释术语候选清单" in term)
    check("脚本含数据型/规则型门槛提示", "数据型门槛" in term and "规则型门槛" in term)

    # 8. 实跑 term_density.py 检查 stdout
    try:
        out = subprocess.run(
            [sys.executable, str(ROOT / "scripts/term_density.py"), "--text", "杠杆收购中SPV的作用是什么？"],
            capture_output=True, text=True, encoding="utf-8", timeout=20,
        ).stdout
        check("实跑输出含候选清单", "未解释术语候选清单" in out)
        check("实跑输出不含密度评级", "密度评级" not in out and "密度评级（" not in out)
        check("实跑输出不含等级评语", not re.search(r"评级[：:]\s*(高|中|低)\s*$", out, re.M))
        check("实跑输出提示人工定级", "不参与定级" in out)
    except Exception as e:
        check("实跑 term_density.py", False, str(e))

    # 8.5 数据模块与作业文档（v2.0）
    dt = read(ROOT / "scripts/data_tools.py") if (ROOT / "scripts/data_tools.py").is_file() else ""
    check("数据模块章节存在", "## 数据模块（v2.0，可选启用）" in skill)
    check("四项分析能力齐备",
          all(k in skill and k in dt for k in ["comps", "events", "underwriters", "case"]))
    check("五条保真硬约束", "保真硬约束（五条，强制）" in skill)
    check("演示数据显式标注 SIMULATED",
          "SIMULATED" in dt and "非真实财务数据" in dt and "虚构" in dt)
    check("数据字典含来源与导出步骤",
          "CSMAR" in read(ROOT / "data" / "data_dictionary.md")
          and "导出步骤" in read(ROOT / "data" / "data_dictionary.md"))
    check("五份作业文档齐备",
          all((ROOT / "docs" / f).is_file() for f in [
              "00-制作说明与心路历程.md", "01-主题与why.md",
              "02-skill调用与制作流程.md", "03-与行业No1的差距.md",
              "04-持续改进记录.md"]))
    check("心路历程标明由本人补写", "由本人补写" in read(ROOT / "docs" / "00-制作说明与心路历程.md"))

    import csv
    numeric = ["营业收入_百万元", "净利润_百万元", "总资产_百万元",
               "资产负债率_百分比", "研发费用_百万元", "总市值_百万元",
               "市盈率_PE", "企业价值倍数_EV_EBITDA"]
    with (ROOT / "data" / "leading_firms_panel.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = list(csv.DictReader(f))
    check("主表 18 行且代码唯一",
          len(rows) == 18 and len({r["证券代码"] for r in rows}) == 18,
          f"实得 {len(rows)} 行")
    bad = []
    for r in rows:
        has_num = any((r.get(k) or "").strip() not in ("", "NA", "N/A") for k in numeric)
        if has_num and ((r.get("数据状态") or "").strip() != "已核验"
                        or (r.get("数据来源") or "").strip() in ("", "待标注")):
            bad.append(r.get("证券代码"))
    check("主表数值均有来源与核验状态", not bad, "未标注：" + "、".join(bad) if bad else "")

    try:
        out_live = subprocess.run(
            [sys.executable, str(ROOT / "scripts/data_tools.py"), "comps", "--industry", "家用电器"],
            capture_output=True, text=True, encoding="utf-8", timeout=20,
        ).stdout
        check("实跑默认模式报告数据缺失",
              "数据缺失" in out_live and "不得据此下结论" in out_live)
        out_demo = subprocess.run(
            [sys.executable, str(ROOT / "scripts/data_tools.py"), "comps",
             "--industry", "家用电器", "--demo"],
            capture_output=True, text=True, encoding="utf-8", timeout=20,
        ).stdout
        check("实跑 demo 带 SIMULATED 警告",
              "SIMULATED" in out_demo and "非真实财务数据" in out_demo)
        check("实跑 demo 输出中位数", "中位数" in out_demo)
    except Exception as e:
        check("实跑 data_tools.py", False, str(e))

    # 8.6 v2.1：数值归一、填报校验与法规隔离
    import importlib.util

    def load_module(name, rel):
        spec = importlib.util.spec_from_file_location(name, ROOT / rel)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod

    fc = load_module("_fc_v21", "scripts/fidelity_check.py")
    n = fc.normalize
    check("归一化：百分数等价",
          n("3%") == n("3.0%") == n("百分之三") == n("３％") == n("3 %"))
    check("归一化：千分位与倍数等价",
          n("1,200") == n("1200") and n("3.0倍") == n("3倍"))
    check("归一化：中文十位", n("百分之三十") == n("30%"))
    check("归一化：反向断言防过度归一",
          n("3%") != n("30%") and n("百分之三") != n("百分之三十"))
    check("归一化：复合读法保留人工复核",
          n("百分之三十点五") != n("30.5%"))
    fc_src = read(ROOT / "scripts" / "fidelity_check.py")
    check("保真比对已接入归一化",
          "orig = normalize(" in fc_src and "rew = normalize(" in fc_src)

    vd = load_module("_vd_v21", "scripts/validate_data.py")
    good = {k: "NA" for k in vd.NUMERIC}
    good.update({"证券代码": "000001", "营业收入_百万元": "100",
                 "数据状态": "已核验", "数据来源": "CSMAR-利润表-20261204",
                 "数据年份": "2024"})
    bad = dict(good)
    bad["数据状态"] = "待填"
    bad["数据来源"] = "待标注"
    e_ok, _, _ = vd.validate_rows([good])
    e_bad, _, _ = vd.validate_rows([bad])
    check("填报校验放行合规行", not e_ok, "、".join(e_ok))
    check("填报校验拦截无来源数值", any("数据来源" in x for x in e_bad))
    check("填报校验拦截未核验状态", any("数据状态" in x for x in e_bad))
    try:
        run = subprocess.run([sys.executable, str(ROOT / "scripts" / "validate_data.py")],
                             capture_output=True, text=True, encoding="utf-8", timeout=20)
        check("实跑填报校验退出码 0", run.returncode == 0 and "错误 0 项" in run.stdout)
    except Exception as e:
        check("实跑填报校验", False, str(e))

    check("两个重点包含核验状态列",
          all("核验状态" in read(REF / "domains" / f"{s}.md")
              for s in ["投资银行", "公司金融"]))
    check("合规台账存在且含硬规则",
          (REF / "70-compliance-checklist.md").is_file()
          and "不得作为保真锚点" in read(REF / "70-compliance-checklist.md"))
    check("SKILL.md 含法规数值隔离", "法规数值隔离" in skill)
    check("字段字典含 CSMAR 字段映射",
          "CSMAR 字段映射" in read(ROOT / "data" / "data_dictionary.md"))

    # 9. 编译缓存与分发包洁净度
    caches = list(ROOT.rglob("__pycache__")) + list(ROOT.rglob("*.pyc"))
    check("skill 目录无编译缓存", not caches, "、".join(str(p.name) for p in caches))
    if args.zip:
        zp = Path(args.zip)
        if not zp.is_file():
            check("分发包存在", False, str(zp))
        else:
            with zipfile.ZipFile(zp) as z:
                names = z.namelist()
                bad = [n for n in names if "__pycache__" in n or n.endswith(".pyc")]
                check("分发包无编译缓存", not bad, "、".join(bad))
                check("分发包含五道样例与盲测记录",
                      any(n.endswith("30-worked-examples.md") for n in names)
                      and any(n.endswith("40-blind-test.md") for n in names)
                      and any(n.endswith("selftest.py") for n in names))
                local = {str(p.relative_to(ROOT)).replace("\\", "/"): p.read_bytes()
                         for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in str(p)}
                mismatched = []
                for n in names:
                    rel = n.replace("finance-question-rewrite/", "", 1)
                    if rel in local and z.read(n) != local[rel]:
                        mismatched.append(rel)
                check("分发包与本地字节一致", not mismatched, "、".join(mismatched))

    # 汇总
    passed = sum(1 for _, ok, _ in results if ok)
    failed = [r for r in results if not r[1]]
    print("=== finance-question-rewrite 结构自检 ===")
    for name, ok, detail in results:
        print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f"  -> {detail}" if detail else ""))
    print(f"=== 合计 {passed}/{len(results)} 通过 ===")
    if failed:
        print("失败项：" + "、".join(n for n, _, _ in failed))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

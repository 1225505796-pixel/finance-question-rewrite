#!/usr/bin/env python3
"""finance-question-rewrite 结构自检：可重复运行，验证文件齐备与规则口径。

用法：
    python scripts/selftest.py
    python scripts/selftest.py --zip <分发包路径>

检查范围：文件齐备、版本与修订记录、量表 15 级与硬性要求、样例数量与六步、
术语库笔误、脚本输出口径、骨架包状态、编译缓存与分发包洁净度。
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
    ]
    missing = [f for f in required if not (ROOT / f).is_file()]
    check("文件齐备（17 项）", not missing, "缺失：" + "、".join(missing) if missing else "")

    skill = read(ROOT / "SKILL.md") if (ROOT / "SKILL.md").is_file() else ""
    rubric = read(REF / "00-diagnosis-rubric.md") if (REF / "00-diagnosis-rubric.md").is_file() else ""
    examples = read(REF / "30-worked-examples.md") if (REF / "30-worked-examples.md").is_file() else ""
    term = read(ROOT / "scripts/term_density.py") if (ROOT / "scripts/term_density.py").is_file() else ""

    # 2. 版本与修订记录
    check("SKILL.md 含 version", bool(re.search(r"^version:\s*\d+\.\d+\.\d+", skill, re.M)))
    check("SKILL.md 含修订记录", "## 修订记录" in skill and "1.1.0" in skill)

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

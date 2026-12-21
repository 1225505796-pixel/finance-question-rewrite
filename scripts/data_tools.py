#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""finance-question-rewrite 数据模块：行业龙头对标、并购事件复盘、头部投行统计、案例题取数。

用法：
    python scripts/data_tools.py comps --industry 家用电器
    python scripts/data_tools.py comps --code 000333
    python scripts/data_tools.py events --year 2024
    python scripts/data_tools.py underwriters
    python scripts/data_tools.py case --code 000333
    # 以上命令加 --demo 可使用内置模拟数据跑通流程

设计约束（对应 SKILL.md「数据模块」五条保真硬约束）：
1. 数值只来自 data/ 下的 CSV 或 --demo 显式标注的模拟数据，不外推、不插值。
2. 只有「数据状态」为「已核验」（demo 为 SIMULATED）的行参与计算，其余计入缺失。
3. 引用数值时同时输出来源与数据年份。
4. --demo 首行打印 SIMULATED 警告，结果不得写入作业正文。
5. 只做事实列示与横向比较，不输出估值或投资判断。
"""
import argparse
import csv
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
MISSING = {"", "NA", "N/A", "na", "null", "None", "待填", "待标注", "-"}
VERIFIED = {"已核验", "SIMULATED"}
NUM_FIELDS = [
    "营业收入_百万元", "净利润_百万元", "总资产_百万元",
    "资产负债率_百分比", "研发费用_百万元", "总市值_百万元",
    "市盈率_PE", "企业价值倍数_EV_EBITDA",
]

# ---------------------------------------------------------------------------
# 内置演示数据：公司名与数值均为虚构，仅用于验证流程。
# 任何情况下都不得把这里的数字当作真实企业财务数据引用。
# ---------------------------------------------------------------------------
DEMO_FIRMS = [
    {"证券代码": "SIM001", "公司简称": "演示甲公司", "行业大类": "家用电器", "上市板块": "演示", "企业类别": "模拟", "数据年份": "SIM-2024", "营业收入_百万元": "120000", "净利润_百万元": "10000", "总资产_百万元": "150000", "资产负债率_百分比": "45", "研发费用_百万元": "4000", "总市值_百万元": "180000", "市盈率_PE": "18", "企业价值倍数_EV_EBITDA": "11", "数据来源": "内置模拟数据", "数据状态": "SIMULATED"},
    {"证券代码": "SIM002", "公司简称": "演示乙公司", "行业大类": "家用电器", "上市板块": "演示", "企业类别": "模拟", "数据年份": "SIM-2024", "营业收入_百万元": "90000", "净利润_百万元": "7200", "总资产_百万元": "110000", "资产负债率_百分比": "52", "研发费用_百万元": "2700", "总市值_百万元": "120000", "市盈率_PE": "16", "企业价值倍数_EV_EBITDA": "9", "数据来源": "内置模拟数据", "数据状态": "SIMULATED"},
    {"证券代码": "SIM003", "公司简称": "演示丙公司", "行业大类": "家用电器", "上市板块": "演示", "企业类别": "模拟", "数据年份": "SIM-2024", "营业收入_百万元": "NA", "净利润_百万元": "NA", "总资产_百万元": "NA", "资产负债率_百分比": "NA", "研发费用_百万元": "NA", "总市值_百万元": "150000", "市盈率_PE": "21", "企业价值倍数_EV_EBITDA": "NA", "数据来源": "内置模拟数据", "数据状态": "SIMULATED"},
    {"证券代码": "SIM004", "公司简称": "演示丁公司", "行业大类": "食品饮料", "上市板块": "演示", "企业类别": "模拟", "数据年份": "SIM-2024", "营业收入_百万元": "60000", "净利润_百万元": "15000", "总资产_百万元": "90000", "资产负债率_百分比": "30", "研发费用_百万元": "900", "总市值_百万元": "300000", "市盈率_PE": "20", "企业价值倍数_EV_EBITDA": "14", "数据来源": "内置模拟数据", "数据状态": "SIMULATED"},
]
DEMO_EVENTS = [
    {"事件编号": "E001", "公告年份": "2022", "收购方": "演示甲公司", "收购方证券代码": "SIM001", "标的名称": "演示标的A", "标的行业大类": "家用电器", "交易类型": "横向并购", "交易金额_百万元": "3200", "主承销商或财务顾问": "中信证券（演示）", "支付方式": "现金", "是否完成": "已完成", "数据来源": "内置模拟数据", "数据状态": "SIMULATED"},
    {"事件编号": "E002", "公告年份": "2023", "收购方": "演示乙公司", "收购方证券代码": "SIM002", "标的名称": "演示标的B", "标的行业大类": "家用电器", "交易类型": "纵向并购", "交易金额_百万元": "1800", "主承销商或财务顾问": "中金公司（演示）", "支付方式": "混合", "是否完成": "已完成", "数据来源": "内置模拟数据", "数据状态": "SIMULATED"},
    {"事件编号": "E003", "公告年份": "2024", "收购方": "演示丁公司", "收购方证券代码": "SIM004", "标的名称": "演示标的C", "标的行业大类": "食品饮料", "交易类型": "混合并购", "交易金额_百万元": "900", "主承销商或财务顾问": "中信证券（演示）", "支付方式": "换股", "是否完成": "进行中", "数据来源": "内置模拟数据", "数据状态": "SIMULATED"},
    {"事件编号": "E004", "公告年份": "2024", "收购方": "演示丙公司", "收购方证券代码": "SIM003", "标的名称": "演示标的D", "标的行业大类": "电子", "交易类型": "要约收购", "交易金额_百万元": "5000", "主承销商或财务顾问": "中信证券（演示）", "支付方式": "现金", "是否完成": "终止", "数据来源": "内置模拟数据", "数据状态": "SIMULATED"},
]


def read_csv(path):
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def load(demo):
    if demo:
        return DEMO_FIRMS, DEMO_EVENTS, True
    return (read_csv(DATA / "leading_firms_panel.csv"),
            read_csv(DATA / "mna_events.csv"), False)


def get(row, field):
    """取数值；缺失、非数值、未核验一律返回 None。"""
    v = (row.get(field) or "").strip()
    if v in MISSING:
        return None
    if (row.get("数据状态") or "").strip() not in VERIFIED:
        return None
    try:
        return float(v)
    except ValueError:
        return None


def show(row, field):
    return f"{field}={row.get(field) or 'NA'}（来源：{row.get('数据来源') or '来源未标注'}；年份：{row.get('数据年份') or 'NA'}）"


def cmd_comps(firms, args):
    industry = args.industry
    if args.code and not industry:
        target = next((r for r in firms if (r.get("证券代码") or "").strip() == args.code), None)
        if target is None:
            print(f"未找到证券代码 {args.code}。请检查主表，或改用 --industry 指定行业。")
            return
        industry = (target.get("行业大类") or "").strip()
        print(f"以 {target.get('公司简称')} 所在行业为对标范围。")
    if not industry:
        print("请指定 --industry 或 --code。")
        return
    peers = [r for r in firms if (r.get("行业大类") or "").strip() == industry]
    print(f"对标行业：{industry}；公司数：{len(peers)}")
    for r in peers:
        print(f"  - {r.get('公司简称')}（{r.get('证券代码')}）｜状态：{r.get('数据状态')}")
    print("指标统计（只列示事实，不给估值结论）：")
    for field in ["市盈率_PE", "企业价值倍数_EV_EBITDA", "资产负债率_百分比", "净利润_百万元"]:
        ok = [v for v in (get(r, field) for r in peers) if v is not None]
        missing = len(peers) - len(ok)
        if len(ok) >= 2:
            print(f"  {field}: 可用 {len(ok)} 家，中位数 {statistics.median(ok):.2f}，缺失 {missing} 家")
        elif len(ok) == 1:
            print(f"  {field}: 可用 1 家（{ok[0]:.2f}），样本不足，不给中位数；缺失 {missing} 家")
        else:
            print(f"  {field}: 数据缺失（0/{len(peers)} 家可用），不得据此下结论")


def cmd_events(events, args):
    rows = events
    if args.industry:
        rows = [r for r in rows if (r.get("标的行业大类") or "").strip() == args.industry]
    if args.year:
        rows = [r for r in rows if (r.get("公告年份") or "").strip() == args.year]
    if args.underwriter:
        rows = [r for r in rows if args.underwriter in (r.get("主承销商或财务顾问") or "")]
    print(f"并购事件：命中 {len(rows)} 条")
    if not rows:
        print("事件表为空或无匹配项。请按 data/data_dictionary.md 填入公开披露的事件后再复盘。")
        return
    for r in rows:
        print(f"  - {r.get('公告年份')} {r.get('收购方')} → {r.get('标的名称')}｜{r.get('交易类型')}｜"
              f"金额 {r.get('交易金额_百万元') or 'NA'} 百万元｜{r.get('主承销商或财务顾问') or 'NA'}｜"
              f"{r.get('是否完成') or 'NA'}｜来源：{r.get('数据来源') or '来源未标注'}")
    vals = [v for v in (get(r, "交易金额_百万元") for r in rows) if v is not None]
    if vals:
        print(f"可核验交易金额合计：{sum(vals):.2f} 百万元（{len(vals)}/{len(rows)} 条可用）")
    else:
        print("交易金额：数据缺失，不得据此下结论")


def cmd_underwriters(events, args):
    print("头部投行／财务顾问项目统计（按主承销商字段聚合）：")
    if not events:
        print("事件表为空，无法统计。请按 data/data_dictionary.md 填入公开披露的事件。")
        return
    groups = {}
    for r in events:
        key = (r.get("主承销商或财务顾问") or "未标注").strip()
        groups.setdefault(key, []).append(r)
    for name, rows in sorted(groups.items(), key=lambda x: -len(x[1])):
        vals = [v for v in (get(r, "交易金额_百万元") for r in rows) if v is not None]
        amt = f"{sum(vals):.2f} 百万元（{len(vals)}/{len(rows)} 条有金额）" if vals else "数据缺失"
        print(f"  {name}: 项目 {len(rows)} 条，金额合计 {amt}")


def cmd_case(firms, args):
    if not args.code:
        print("请指定 --code。")
        return
    r = next((x for x in firms if (x.get("证券代码") or "").strip() == args.code), None)
    if r is None:
        print(f"未找到证券代码 {args.code}。")
        return
    print(f"案例题取数：{r.get('公司简称')}（{r.get('证券代码')}，{r.get('行业大类')}）")
    usable = [(f, get(r, f)) for f in NUM_FIELDS if get(r, f) is not None]
    if not usable:
        print("数据待填，不可生成案例数字。请改用定性表述，并在题目中说明数据待补。")
        return
    for f, v in usable:
        print(f"  截至 {r.get('数据年份') or 'NA'}，{r.get('公司简称')}{f} 为 {v:.2f}"
              f"（来源：{r.get('数据来源') or '来源未标注'}）")
    print("以上句子可直接作为『结合案例版』题首事实句；不得补写未列出的指标。")


def main():
    ap = argparse.ArgumentParser(description="行业龙头数据模块（教学用，不构成投资建议）")
    ap.add_argument("command", choices=["comps", "events", "underwriters", "case"])
    ap.add_argument("--industry", help="行业大类")
    ap.add_argument("--code", help="证券代码")
    ap.add_argument("--year", help="公告年份")
    ap.add_argument("--underwriter", help="主承销商或财务顾问")
    ap.add_argument("--demo", action="store_true", help="使用内置 SIMULATED 模拟数据（不得用于作业正文）")
    args = ap.parse_args()

    if args.demo:
        print("【演示数据 SIMULATED，非真实财务数据】本输出仅用于跑通流程与课堂演示，不得写入作业正文或 gap 文档。")
    firms, events, _ = load(args.demo)
    if not args.demo:
        print(f"数据来源：data/ 目录；公司主表 {len(firms)} 行，事件表 {len(events)} 行。")
    print("【教学用途】本模块只做事实列示与横向比较，不输出估值结论或投资建议。")
    print("-" * 60)

    if args.command == "comps":
        cmd_comps(firms, args)
    elif args.command == "events":
        cmd_events(events, args)
    elif args.command == "underwriters":
        cmd_underwriters(events, args)
    else:
        cmd_case(firms, args)
    return 0


if __name__ == "__main__":
    sys.exit(main())

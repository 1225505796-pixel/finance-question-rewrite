#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""数据填报校验：拦住"填了数值却没写来源／没标核验状态"的行。

用法：
    python scripts/validate_data.py
    python scripts/validate_data.py --firms <CSV> --events <CSV>

设计原则：数据未填不算错误，只计入"待填"统计；一旦出现数值，
就必须同时具备「数据状态=已核验」「具体数据来源」「合法数据年份」。
退出码 0 表示无错误，1 表示存在必须修正的行。
"""
import argparse
import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

NUMERIC = [
    "营业收入_百万元", "净利润_百万元", "总资产_百万元",
    "资产负债率_百分比", "研发费用_百万元", "总市值_百万元",
    "市盈率_PE", "企业价值倍数_EV_EBITDA",
]
NON_NEGATIVE = [k for k in NUMERIC if k not in ("资产负债率_百分比",)]
NA = {"", "NA", "N/A", "na", "null", "None", "待填", "待标注", "-"}
BAD_SOURCE = {"", "待标注", "NA", "N/A", "-"}


def _val(row, key):
    return (row.get(key) or "").strip()


def validate_rows(rows, numeric=NUMERIC):
    """返回 (errors, warnings, stats)。rows 为 DictReader 结果。"""
    errors, warnings = [], []
    stats = {"总行数": len(rows), "待填行数": 0, "含数值行数": 0}
    seen = set()

    for line, row in enumerate(rows, start=2):
        tag = f"第 {line} 行（{_val(row, '证券代码') or '无代码'}）"
        code = _val(row, "证券代码")
        if not re.fullmatch(r"\d{6}", code):
            errors.append(f"{tag}：证券代码不是 6 位数字")
        if code in seen:
            errors.append(f"{tag}：证券代码重复")
        seen.add(code)

        filled = [k for k in numeric if _val(row, k) not in NA]
        if not filled:
            stats["待填行数"] += 1
            continue
        stats["含数值行数"] += 1

        for k in filled:
            try:
                float(_val(row, k))
            except ValueError:
                errors.append(f"{tag}：{k} 不是合法数值（{_val(row, k)}）")

        if _val(row, "数据状态") != "已核验":
            errors.append(f"{tag}：含数值但数据状态不是『已核验』")
        if _val(row, "数据来源") in BAD_SOURCE:
            errors.append(f"{tag}：含数值但缺少具体数据来源")
        if not re.fullmatch(r"(19|20)\d{2}", _val(row, "数据年份")):
            errors.append(f"{tag}：含数值但数据年份不是合法年份")

        for k in filled:
            try:
                v = float(_val(row, k))
            except ValueError:
                continue
            if k == "资产负债率_百分比" and not (0 <= v <= 100):
                errors.append(f"{tag}：资产负债率 {v} 超出 0–100 范围")
            elif k in NON_NEGATIVE and v < 0:
                warnings.append(f"{tag}：{k} 为负值（{v}），若为亏损／负 PE 请在来源中注明口径")
    return errors, warnings, stats


def validate_events(rows):
    errors = []
    seen = set()
    for line, row in enumerate(rows, start=2):
        tag = f"事件表第 {line} 行"
        eid = _val(row, "事件编号")
        if not eid:
            errors.append(f"{tag}：事件编号为空")
        if eid in seen:
            errors.append(f"{tag}：事件编号重复")
        seen.add(eid)
        if not re.fullmatch(r"(19|20)\d{2}", _val(row, "公告年份")):
            errors.append(f"{tag}：公告年份不是合法年份")
        if _val(row, "交易金额_百万元") not in NA:
            try:
                float(_val(row, "交易金额_百万元"))
            except ValueError:
                errors.append(f"{tag}：交易金额不是合法数值")
            if _val(row, "数据状态") != "已核验":
                errors.append(f"{tag}：含交易金额但数据状态不是『已核验』")
            if _val(row, "数据来源") in BAD_SOURCE:
                errors.append(f"{tag}：含交易金额但缺少具体数据来源")
    return errors


def read_csv(path):
    if not path.is_file():
        return []
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser(description="数据填报校验")
    ap.add_argument("--firms", default=str(DATA / "leading_firms_panel.csv"))
    ap.add_argument("--events", default=str(DATA / "mna_events.csv"))
    args = ap.parse_args()

    firms = read_csv(Path(args.firms))
    events = read_csv(Path(args.events))
    errors, warnings, stats = validate_rows(firms)
    errors += validate_events(events)

    print("=== 数据填报校验（v2.1） ===")
    print(f"公司主表：{stats['总行数']} 行，其中待填 {stats['待填行数']} 行，含数值 {stats['含数值行数']} 行")
    print(f"并购事件表：{len(events)} 行")
    print(f"错误 {len(errors)} 项，警告 {len(warnings)} 项")
    if errors:
        print("\n必须修正：")
        for e in errors:
            print(f"  [错误] {e}")
    if warnings:
        print("\n需确认口径：")
        for w in warnings:
            print(f"  [警告] {w}")
    if not errors and not warnings:
        print("\n结论：未发现无来源数值。数据未填属正常状态，不算错误。")
    print("\n提示：本脚本只校验填报规范，不核验数值真伪；数值真伪须回溯 CSMAR／年报原文。")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())

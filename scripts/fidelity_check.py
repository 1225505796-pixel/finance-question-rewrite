#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""比对原题与改写稿，提示可能丢失的数字、条款与公式要素。

用法：
    python fidelity_check.py <原题文件> <改写稿文件>

输出：疑似缺失项清单与人工复核提示。
v2.1：比较前做数值等价归一，消除 3% / 3.0% / 百分之三 / ３％ / 1,200 等
      等价写法造成的误报；复杂中文读法（如"三十点五"）不归一，保留人工复核。
脚本只做字符级提示，不判断语义；人工判断优先。
"""
import sys
import re
import argparse

_FW_MAP = str.maketrans("０１２３４５６７８９％．，", "0123456789%.,")
_CN_DIGIT = {"零": 0, "〇": 0, "一": 1, "二": 2, "两": 2, "三": 3, "四": 4,
             "五": 5, "六": 6, "七": 7, "八": 8, "九": 9}
_UNIT = {"十": 10, "百": 100, "千": 1000}


def _cn_to_int(s):
    """仅解析 0–9999 的常见中文整数读法；无法解析返回 None。"""
    if s.isdigit():
        return int(s)
    total, number = 0, 0
    for ch in s:
        if ch in _CN_DIGIT:
            number = _CN_DIGIT[ch]
        elif ch in _UNIT:
            total += (number if number else 1) * _UNIT[ch]
            number = 0
        else:
            return None
    return total + number


def _pct(m):
    raw = m.group(1)
    if any(c.isdigit() for c in raw) and all(c.isdigit() or c == "." for c in raw):
        try:
            return f"{float(raw):g}%"
        except ValueError:
            return m.group(0)
    val = _cn_to_int(raw)
    return f"{val}%" if val is not None else m.group(0)


def normalize(text):
    """数值等价归一：只改数值表达式，不动中文标点与行文。"""
    t = text.translate(_FW_MAP)                                    # ３％ → 3%
    t = re.sub(r"(\d)\s+(?=[%倍])", r"\1", t)                      # "3 %" → "3%"
    t = re.sub(r"百分之([零〇一二两三四五六七八九十百千\d.]+)", _pct, t)
    t = re.sub(r"(?<=\d),(?=\d{3}(?!\d))", "", t)                 # 1,200 → 1200
    t = re.sub(r"(\d+(?:\.\d+)?)([%倍])",
               lambda m: f"{float(m.group(1)):g}{m.group(2)}", t)  # 3.0% → 3%
    return t


def extract(text):
    """抽取六类锚点的字符级特征（输入应为归一化后的文本）。"""
    anchors = {}
    # 数字（含百分号、倍数、年份、期限）
    anchors["数字"] = set(re.findall(r"\d+(?:\.\d+)?\s*(?:%|倍|年|个月|日|单|元|万亿)?", text))
    # 条款编号
    anchors["条款"] = set(re.findall(r"第[一二三四五六七八九十百零〇\d]+条(?:第[一二三四五六七八九十\d]+款)?", text))
    # 公式/等式（含等号或数学符号的片段）
    anchors["公式"] = set(re.findall(r"[A-Za-z()（）][^\n。；]{0,40}=[^\n。；]{0,60}", text))
    # 关键英文缩写与术语
    anchors["术语"] = set(re.findall(r"\b[A-Z]{2,6}\b", text))
    # 括号内容（常为限定条件）
    anchors["括号限定"] = set(re.findall(r"[（(]([^）)]{1,40})[）)]", text))
    return anchors


def main():
    ap = argparse.ArgumentParser(description="改写稿保真差异比对（v2.1 数值等价归一）")
    ap.add_argument("original", help="原题文本文件")
    ap.add_argument("rewritten", help="改写稿文本文件")
    args = ap.parse_args()

    with open(args.original, encoding="utf-8") as f:
        orig_raw = f.read()
    with open(args.rewritten, encoding="utf-8") as f:
        rew_raw = f.read()

    orig = normalize(orig_raw)
    rew = normalize(rew_raw)

    a_orig = extract(orig)
    a_rew = extract(rew)

    print("=== 保真差异比对结果（v2.1 数值等价归一） ===")
    total_missing = 0
    for category, items in a_orig.items():
        rew_cat = a_rew.get(category, set())
        missing = [x for x in items if x and x not in rew and not any(x in r for r in rew_cat)]
        if missing:
            print(f"\n[{category}] 疑似缺失 {len(missing)} 项：")
            for m in sorted(missing):
                print(f"  - {m}")
            total_missing += len(missing)

    print(f"\n=== 合计疑似缺失：{total_missing} 项 ===")
    print("人工复核：")
    print("1. 已自动归一：3% ≡ 3.0% ≡ 百分之三 ≡ ３％；1,200 ≡ 1200；3.0倍 ≡ 3倍。")
    print("2. 未自动归一：复合中文读法（三十点五、二千三百）、中文'成数'、单位换算，须人工确认。")
    print("3. 条款、公式、括号限定的缺失通常属于真实丢失，必须补回。")
    print("4. 确认属题干冗余而有意省略的，在校验结论中标注'确认冗余'。")


if __name__ == "__main__":
    main()

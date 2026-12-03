#!/usr/bin/env python3
"""比对原题与改写稿，提示可能丢失的数字、条款与公式要素。

用法：
    python fidelity_check.py <原题文件> <改写稿文件>

输出：疑似缺失项清单与人工复核提示。
脚本只做字符级提示，不判断语义；人工判断优先。
"""
import sys
import re
import argparse


def extract(text):
    """抽取六类锚点的字符级特征。"""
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
    ap = argparse.ArgumentParser(description="改写稿保真差异比对")
    ap.add_argument("original", help="原题文本文件")
    ap.add_argument("rewritten", help="改写稿文本文件")
    args = ap.parse_args()

    with open(args.original, encoding="utf-8") as f:
        orig = f.read()
    with open(args.rewritten, encoding="utf-8") as f:
        rew = f.read()

    a_orig = extract(orig)
    a_rew = extract(rew)

    print("=== 保真差异比对结果 ===")
    total_missing = 0
    for category, items in a_orig.items():
        # 改写稿中对应类别的字符串集合
        rew_cat = a_rew.get(category, set())
        missing = [x for x in items if x and x not in rew and not any(x in r for r in rew_cat)]
        # 数字类允许被中文读法替代，单独提示
        if missing:
            print(f"\n[{category}] 疑似缺失 {len(missing)} 项：")
            for m in sorted(missing):
                print(f"  - {m}")
            total_missing += len(missing)

    print(f"\n=== 合计疑似缺失：{total_missing} 项 ===")
    print("人工复核：")
    print("1. 数字类可能被中文读法（如'百分之三十'）替代，需人工确认。")
    print("2. 条款、公式、括号限定的缺失通常属于真实丢失，必须补回。")
    print("3. 确认属题干冗余而有意省略的，在校验结论中标注'确认冗余'。")


if __name__ == "__main__":
    main()

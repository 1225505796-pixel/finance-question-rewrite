#!/usr/bin/env python3
"""列出题干中命中术语库的专业词，供人工判断是否需要补充解释。

用法：
    python term_density.py <题目文本文件>
    python term_density.py --text "题干文字"

输出：未解释术语候选清单（按领域分组）与纯计数。
本脚本不设等级、不输出"高/中/低"评语，也不参与诊断定级；
是否构成"门槛过高"及轻/中/重，一律由人工按
references/00-diagnosis-rubric.md 判定。
"""
import argparse

# 术语库：按子领域分组。命中即列入候选清单，由人工确认题干是否已解释。
TERMS = {
    "通用金融": [
        "现值", "折现", "终值", "期望收益", "风险溢价", "无风险利率",
        "现金流", "资本成本", "机会成本", "边际", "均衡", "套利",
    ],
    "投资银行": [
        "要约收购", "协议收购", "豁免", "预受要约", "合并", "吸收合并",
        "杠杆收购", "反收购", "毒丸", "驱鲨剂", "白衣骑士", "SPV",
        "并购贷款", "夹层融资", "承销", "保荐", "尽职调查", "对价",
        "强制要约", "退市新规", "预受", "换股",
    ],
    "公司金融": [
        "协同效应", "资本结构", "WACC", "ROIC", "ROE", "EBITDA",
        "实物期权", "MM定理", "税盾", "代理成本", "财务困境成本",
        "估值", "DCF", "NPV", "净现值", "DDM", "资本预算",
    ],
    "投资学": [
        "CAPM", "贝塔", "β", "阿尔法", "α", "夏普比率", "久期",
        "凸性", "因子", "有效市场", "超额收益", "波动率", "收益率曲线",
        "市场组合", "系统性风险", "年化",
    ],
}


def scan(text):
    """返回按领域分组的命中词清单。"""
    hits = {}
    for domain, terms in TERMS.items():
        found = [t.strip() for t in terms if t.strip() and t.strip() in text]
        if found:
            hits[domain] = found
    return hits


def main():
    ap = argparse.ArgumentParser(description="未解释术语候选清单扫描")
    ap.add_argument("file", nargs="?", help="题目文本文件路径")
    ap.add_argument("--text", help="直接传入题干文字")
    args = ap.parse_args()

    if args.text:
        text = args.text
    elif args.file:
        with open(args.file, encoding="utf-8") as f:
            text = f.read()
    else:
        ap.error("需提供文件路径或 --text 参数")

    hits = scan(text)
    total = sum(len(v) for v in hits.values())

    print(f"题干字数：{len(text)}")
    print(f"命中术语数：{total}（纯计数，不作等级判断）")
    if hits:
        print("—— 未解释术语候选清单（按领域）——")
        for domain, terms in hits.items():
            print(f"[{domain}] " + "、".join(terms))
    else:
        print("未命中术语库词条。注意：这不代表题目没有门槛。")

    print("—— 判定提示 ——")
    print("1. 逐词确认题干是否已给出全称或解释；未解释的缩写补全全称，专业词追加一句辅助解释。")
    print("2. 按诊断量表'门槛过高'维度人工判定级别；本脚本输出不含等级，不参与定级。")
    print("3. 数据型门槛（缺作答数据）与规则型门槛（引用教材外规则未给条款）不在识别范围，须人工排查。")
    print("4. 命中为 0 不等于门槛为 0。")


if __name__ == "__main__":
    main()

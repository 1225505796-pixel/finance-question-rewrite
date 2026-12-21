# data／行业龙头数据层

本目录是 `finance-question-rewrite` v2.0 的数据层，用于把"结合案例版"题目中的数字从人工编写改为**可核验、可追溯**的行业龙头公开数据。

## 一、公开网址（作业要求：data 上传到网上并提供网址）

仓库地址：`https://github.com/1225505796-pixel/finance-question-rewrite`

| 文件 | 网址 |
|---|---|
| 公司主表 | `https://github.com/1225505796-pixel/finance-question-rewrite/blob/main/data/leading_firms_panel.csv` |
| 并购事件模板 | `https://github.com/1225505796-pixel/finance-question-rewrite/blob/main/data/mna_events.csv` |
| 数据字典 | `https://github.com/1225505796-pixel/finance-question-rewrite/blob/main/data/data_dictionary.md` |
| 本说明 | `https://github.com/1225505796-pixel/finance-question-rewrite/blob/main/data/README.md` |

若需要程序直连的纯文本地址，把上面的 `https://github.com/` 换成 `https://raw.githubusercontent.com/`，并去掉路径中的 `/blob`。

## 二、文件清单

| 文件 | 内容 | 状态 |
|---|---|---|
| `leading_firms_panel.csv` | 18 家行业龙头上市公司与头部投行的公开基础信息（证券代码、简称、行业大类、上市板块、企业类别） | 基础字段已填；财务数值列全部 `NA`，待核验填入 |
| `mna_events.csv` | 并购事件表模板，仅表头 | 待填 |
| `data_dictionary.md` | 字段、单位、口径、CSMAR／年报导出步骤、使用边界 | 已完成 |
| `README.md` | 本文件 | 已完成 |

**为什么数值列是空的**：本作业不接受无法回溯到公开来源的财务数字。公司代码、简称、行业大类、上市板块属于公开事实，可以直接列出；营业收入、净利润、市盈率等数值必须从 CSMAR、巨潮资讯网年报或交易所披露文件导出，并由填写者逐行标注来源与日期。填法见 `data_dictionary.md` 第四节。

## 三、三步填写法

1. 按 `data_dictionary.md` 第四节的字段映射，从 CSMAR／年报导出数据，单位统一为百万元与百分比。
2. 把数值写入 `leading_firms_panel.csv` 对应列，填 `数据年份`，把 `数据来源` 写成"库名／表名＋导出日期"，把 `数据状态` 从 `待填` 改为 `已核验`。
3. 运行 `python scripts/data_tools.py comps --industry 食品饮料` 检查统计结果；若输出"数据缺失"，说明该行业尚有未核验的行。

## 四、脚本演示（无需真实数据即可跑通）

```bash
python scripts/data_tools.py comps --industry 家用电器 --demo
python scripts/data_tools.py events --demo
python scripts/data_tools.py underwriters --demo
python scripts/data_tools.py case --code SIM001 --demo
```

`--demo` 会打印 `【演示数据 SIMULATED，非真实财务数据】`，其中的数值是脚本内置的模拟值，仅用于验证流程，**不得作为作业结论引用**。

## 五、免责声明

- 本目录数据用于课程教学与题目生成练习，**不构成投资建议**，不得用于估值结论或实证论文。
- 行业大类为教学归集，非申万官方分类；精确分类以数据库为准。
- 任何未标注来源、数据状态非 `已核验` 的数值，脚本一律按缺失处理。

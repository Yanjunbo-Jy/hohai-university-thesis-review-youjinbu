# Hohai University Thesis Review（YouJinBu）

面向河海大学硕士、博士学位论文及过程材料的 Codex 技能，用于格式审查、盲审匿名核查、
章节论证、摘要与前言优化、参考文献和图表检查，以及开题、中期、评阅答辩和归档材料审查。

> 本仓库是第三方开源项目，不是河海大学官方发布物。仓库不包含学校原版模板、PDF、DOCX
> 或任何个人论文、学号、姓名和档案数据。格式规则为离线蒸馏摘要；正式提交时以学校、
> 学院及当年批次的最新通知为准。

## 主要功能

1. 学位论文审查：格式、盲审/署名双版、题目、前言、摘要、目录、结论、参考文献、图表、
   公式和附录。
2. 期刊论文审查：摘要、引言、方法、结果、讨论、结论、图表和投稿材料。
3. 过程材料审查：学习计划、文献综述、开题、中期、学术活动、专利、查重、论文评阅、
   答辩申请及决议、电子海报、业务档案和学位信息上报。
4. 专项核查：参考文献真实性、图表重复、术语与 AI 模板语、盲审匿名、Word/PDF 元数据、
   目录书签和量化评分。
5. 共同思考：老师意见提炼、修改方案对抗、章节组织和答辩故事线。
6. 优化生成：用户明确要求时生成候选文本或重构结构，不编造数据、引文、实验和作者贡献。

默认只读审查；只有用户明确要求时才修改论文文件。

## 离线规则

主要离线依据截至 2026-12-16，包括：

- 河海研〔2020〕54号及学位论文编写格式规定、各类学位模板和示例；
- 2021年启用的博士论文评阅送审及答辩事项；
- 港航院模板、过程表、业务档案目录和学术活动要求；
- 2026年4月启用的专业学位博士模板、2024年修订的档案目录等。

没有本地文件也会使用内置离线规则；如用户提供更新通知，则以更新文件为准。

可选本地目录由使用者自行指定，不绑定固定盘符：

- `<HOHAI_REQUIREMENTS_DIR>`：学校格式和送审文件；
- `<HOHAI_FORMS_DIR>`：开题、中期、档案等过程表；
- `<HOHAI_TEMPLATES_DIR>`：学院和校级模板、示例；
- `<LOCAL_JOURNAL_LITERATURE_DIR>`：可选领域期刊文献目录；
- `<LOCAL_REFERENCE_THESIS_PDF>`：可选排版参考论文。

## 安装

将仓库克隆到 Codex skills 目录：

```powershell
git clone https://github.com/<your-account>/hohai-university-thesis-review-youjinbu.git `
  "$env:USERPROFILE\.codex\skills\hohai-university-thesis-review-youjinbu"
```

安装后可在请求中显式调用：

```text
Use $hohai-university-thesis-review-youjinbu to review this Hohai University thesis.
```

也可以使用中文触发词“大论文审查”“盲审审查”“开题报告审查”“小论文审查”等。

## 依赖

审查脚本需要 Python 3.10+：

```powershell
python -m pip install -r requirements.txt
```

运行脚本示例：

```powershell
python scripts/thesis_audit.py "<thesis_directory>"
```

## 隐私与使用边界

- 脚本只在本地读取 DOCX/PDF，不会上传论文。
- 审查结论只覆盖实际检查的文件和项目，不替代学校查重、官方格式审查、成果认定或专家评审。
- 不得用本技能伪造数据、参考文献、作者贡献或规避学术诚信审查。
- 公开仓库不附带学校原始规范文件；需要原版表格时请从学校或学院官方渠道获取。

## License

本项目采用 MIT License，具体条件见仓库根目录的 `LICENSE` 文件。MIT License 只适用于
本仓库的原创代码和说明文档，不授予使用或再分发河海大学官方模板、标准声明文本、
学校标识或第三方论文及其图表的权利；详见 `NOTICE.md`。

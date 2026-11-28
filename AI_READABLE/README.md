# LLAW6328 AI 可读原文

从 [MASTER_INDEX.md](MASTER_INDEX.md) 开始，按课程节次和资料类别定位原文；具体转换缺口、审核原因和跳过原因见 [CONVERSION_REPORT.md](CONVERSION_REPORT.md)。

本目录仅为原文提取及格式转换，保留双语、案例、课堂内容、姓名、学号及考试材料，不作总结、翻译、脱敏或改写。用户已确认全部材料可转换，本轮已取消上一轮审核拦截；待审核数量为 0，所有可提取正文均写出。

`SOURCE_BASELINE.json` 保存任务开始时全部原始文件的 SHA-256；`INVENTORY.json` 保存每个原始文件及 ZIP 成员的检查记录；`FINAL_VERIFICATION.json` 保存源文件保护与索引核验结果。所有新增内容仅位于本目录。

## 脚本

使用 Python 3.13、PyMuPDF 2.1（核心文本提取与线条表格检测，不使用可选 AI 版面模型）和 openpyxl 3.1.5。依赖及临时工作目录 `_work/` 已排除提交。

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:TEMP = (New-Item -ItemType Directory -Force AI_READABLE/_work/tmp).FullName
$env:TMP = $env:TEMP
python -B -m pip install --no-cache-dir --no-compile --target AI_READABLE/_work/deps -r AI_READABLE/requirements.txt
python -B AI_READABLE/media_ocr.py
powershell -NoProfile -ExecutionPolicy Bypass -File AI_READABLE/ocr_windows.ps1 -Manifest AI_READABLE/_work/ocr_manifest.json
python -B AI_READABLE/convert.py --refresh-generated
python -B AI_READABLE/enrich.py
python -B AI_READABLE/validate_content.py
python -B AI_READABLE/enrich.py
python -B AI_READABLE/verify.py
```

转换器只读取 `SOURCE_BASELINE.json` 中的源路径，ZIP 内容在内存读取，不解压至原始目录。已存在的转换目标默认拒绝覆盖；`--refresh-generated` 只允许更新既有清单记录中与原始路径一致的本次生成目标。重新转换前应检查现有成果。不得删除或更改任何原始资料。

OCR 使用本机 Windows.Media.Ocr 识别器，先按图片内容哈希去重，识别结果按行补充于正文，附误差说明；原有文字层保留。图表附文字位置、原生数据或连接器关系。未能完整表达的非文字视觉信息、音视频及公式排版等作为技术缺口逐项列明，不阻止正文生成。自动完整性检查不等于人工逐字校对。

较大 Markdown 原文按顺序分卷，每卷小于 900 KB，入口列出全部链接；原文正文哈希核验覆盖拼接后的完整内容。OCR 原始词框结果分批存放于 `OCR_DETAILS/`，`OCR_AUDIT.json` 提供对应关系。`PRIOR_SCOPE.json` 记录上一轮 76、9、27、40 份条目的来源，用于核对本轮逐项落实情况。

# LLAW6328 AI 可读原文

从 [MASTER_INDEX.md](MASTER_INDEX.md) 开始，按课程节次和资料类别定位原文；具体转换缺口、审核原因和跳过原因见 [CONVERSION_REPORT.md](CONVERSION_REPORT.md)。

本目录仅为原文提取及格式转换。保留原始资料全部重复、双语、案例和课堂内容，不作总结或翻译。待隐私及版权审核文件只有定位记录，正文没有写入磁盘或提交；源文件路径中的原有名称按任务要求保留。

`SOURCE_BASELINE.json` 保存任务开始时全部原始文件的 SHA-256；`INVENTORY.json` 保存每个原始文件及 ZIP 成员的检查记录；`FINAL_VERIFICATION.json` 保存源文件保护与索引核验结果。所有新增内容仅位于本目录。

## 脚本

使用 Python 3.13、PyMuPDF 2.1（核心文本提取与线条表格检测，不使用可选 AI 版面模型）和 openpyxl 3.1.5。依赖及临时工作目录 `_work/` 已排除提交。

```powershell
$env:PYTHONDONTWRITEBYTECODE = '1'
$env:TEMP = (New-Item -ItemType Directory -Force AI_READABLE/_work/tmp).FullName
$env:TMP = $env:TEMP
python -B -m pip install --no-cache-dir --no-compile --target AI_READABLE/_work/deps -r AI_READABLE/requirements.txt
python -B AI_READABLE/convert.py
python -B AI_READABLE/enrich.py
python -B AI_READABLE/verify.py
```

转换器只读取 `SOURCE_BASELINE.json` 中的源路径，ZIP 内容在内存读取，不解压至原始目录。已存在的转换目标默认拒绝覆盖；`--refresh-generated` 只允许更新既有清单记录中与原始路径一致的本次生成目标。重新转换前应检查现有成果。不得删除或更改任何原始资料。

编号保留 OOXML 编号定义及计数，复杂显示形式需要人工校对。PDF 中的图片和矢量图未被当作已识别文字；未安装 OCR 引擎时，扫描候选页明确列为待处理。自动完整性检查不等于逐页人工校对，也不代表已取得公开传播许可。

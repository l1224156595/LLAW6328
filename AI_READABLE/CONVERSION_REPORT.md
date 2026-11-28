# 转换报告

日期：2026-11-28（Asia/Shanghai）。目标仓库：l1224156595/LLAW6328。

- 原始仓库文件：167（不含 .git 和 AI_READABLE）
- ZIP 成员文件：17（额外单列，不重复计入原始仓库文件）
- 应转换文件：136（包含重复及待审核，含 ZIP 成员）
- 完整转换：24
- 部分转换：9
- 失败：0
- 待审核：76
- 重复：27
- 跳过：40
- 容器已核验：8

## 提取与核验方法

递归扫描原始文件并在内存中读取 ZIP 每个成员，核对 CRC32；SHA-256 完全相同时才判为重复。所有原始文件转换前后均以基线 SHA-256 核验。逐文件诊断见 INVENTORY.json，含逐页/逐幻灯片/工作表及 DOCX 文本节点检查。所有文本以 UTF-8 写出。

PDF 保留逐页完整文本，并额外提取表格，不以表格替换正文。脚注与标题文字保留，但复杂版面、阅读顺序、图形语义仍需人工核对；含图像或矢量绘图一律保守标为部分转换。检测扫描候选页并明确标记；当前无 OCR 引擎，未伪称 OCR 完成。DOCX 按 XML 顺序保留正文、编号信息、表格、脚注、尾注、页眉页脚、批注和修订文字；不依据文件扩展名判成功。PPTX 按 presentation.xml 的顺序遍历幻灯片及备注关系，包括隐藏幻灯片；表格与图表底层数据保留，图片/图形另标缺口。XLSX 逐表输出行列坐标、公式和缓存值，缓存缺失不等同于计算结果为零。已有 Markdown/TXT 保留正文，不改写。

## 隐私及版权审核

公开仓库中不保存待审核文件的正文；仅保留定位元数据与审核原因。检查学生字段、疑似学号、邮箱、考试文件及版权/保密限制；小组和作业资料保守待审核。限制词可能来自案例或引文，属于候选审核而非法律结论。未使用姓名识别模型；未触发规则不代表已取得版权许可，发布前仍需材料权利人确认。

## 每个未完整转换文件及原因

| 原始路径 | 状态 | 原因 |
| --- | --- | --- |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/同传转写导出_20261003_2314.zip | 容器已核验 | 逐成员读取并以 SHA-256 对比；不向原目录解压 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC04/同传转写导出_20261008_1609.zip | 容器已核验 | 逐成员读取并以 SHA-256 对比；不向原目录解压 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/同传转写导出_20261119_0335.zip | 容器已核验 | 逐成员读取并以 SHA-256 对比；不向原目录解压 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC06/同传转写导出_20261119_0347.zip | 容器已核验 | 逐成员读取并以 SHA-256 对比；不向原目录解压 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC07/同传转写导出_20261119_0355.zip | 容器已核验 | 逐成员读取并以 SHA-256 对比；不向原目录解压 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC09/同传转写导出_20261119_0422.zip | 容器已核验 | 逐成员读取并以 SHA-256 对比；不向原目录解压 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/同传转写导出_20261128_2102.zip | 容器已核验 | 逐成员读取并以 SHA-256 对比；不向原目录解压 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/同传转写导出_20261128_2103.zip | 容器已核验 | 逐成员读取并以 SHA-256 对比；不向原目录解压 |
| .gitattributes | 跳过 | 未支持/无课程文本价值的文件类型 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC01/Clanchy Maritime Arbitration_26_09_17_14_32_47.pdf | 部分转换 | Page 2：存在 4 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 3：存在 1 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 5：存在 1 个矢量绘图对象，图表/连线/版面语义需人工核验 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC01/Dr. Neoh Slides Ciarb Logo The_Evolution_of_Arbitration_Law_From_UK_Origins_to_Global_Harmonization (12 Feb 2026).pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC02/6328_Group 2_final version.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC02/Pre-BIMCO Dispute Resolution 2.0.pptx | 待审核 | 正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC02/Reading1-Clancy The Anatomy of international arbitration.pdf | 部分转换 | Page 3：存在 1 个矢量绘图对象，图表/连线/版面语义需人工核验 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC02/Slides.pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/Class 3 - SMA-Arbitrator-Vol-56-Number-1-July-2026.pdf | 部分转换 | Page 1：存在 23 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 2：存在 3 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 3：存在 3 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 4：存在 3 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 5：存在 3 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 6：存在 3 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 7：存在 4 个矢量绘图对象，图表/连线/版面语义需人工核验 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/Class 3 Presentations.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/Class 3 Slides as uploaded Where are maritime arbitrations being heard and under what law.pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/Class3_3Files_Bilingual_Notes.docx | 待审核 | 正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/Group 4-China Arbitration Law Reform.pdf | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/LLAW6328_Class3_Required_Readings_Bilingual_Notes.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/LLAW6328_Class3_Slides_中英互译PPT.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/maritime arbitration in China (1).pdf | 待审核 | 正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/同传转写导出/上半节课.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/同传转写导出/下半节课.docx | 待审核 | 正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC04/Group 6 LMAA vs HKMAG.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC04/g7-LMAA and SCMA Compared.pptx | 待审核 | 幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核；正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC04/同传转写导出_20261008_1609/仲裁地法律适用研讨会.docx | 待审核 | 正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC04/同传转写导出_20261008_1609/海事仲裁统计数据研讨.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/Class 5 (ASIA) ARIAS Arbitration Rules (2025) Draft July 2025.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/Class 5 22 Octber 2026 as uploaded.pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/Class 5 Presentations.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/Group 8_ComparisonTable.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核；正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/Group 9-ARIAS Asia.pdf | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/Group8_ENv.HK_Slides.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核；正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/同传转写导出_20261119_0335/Class5 录音 (1).docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/同传转写导出_20261119_0335/Class5 录音 (2).docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/预习笔记.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC06/Class 6 Group 11 - Emergency Arbitration by Sandra Quintaje  Gu Lifei.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核；正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC06/Class 6 Slides Time as uploaded.pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC06/Group 10 ― Commencing Maritime Arbitration.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC06/同传转写导出_20261119_0347/Class6-录音转写 (1).docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC06/同传转写导出_20261119_0347/Class6-录音转写 (2).docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC07/Class 7 - Presentations.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC07/Class 7 Slides Tribunal and Court Support.pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC07/Class 7# Slides Security as correctly uploaded .pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC07/Ship Arrest.pptx | 待审核 | 幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC08/Class 8 Group3 Security for Costs Application.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC08/Class 8_Slides added examples of clauses and highlights.pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围；考试内容或学生身份/分组信息；须隐私及使用权限审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC08/Class 8_Slides as uploaded .pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC08/Group 14 – CMAC v LMAA rules.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核；正文出现疑似学生编号；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核；正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC08/录音转写稿.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC09/Class 9_Slides As Uploaded.pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC09/Class9_Slides_Bilingual（PPT翻译）.pdf | 部分转换 | PDF 含嵌入附件，未转换附件内容；Page 10：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 11：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 12：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 13：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 14：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 15：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 16：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 17：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 18：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 19：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 1：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 20：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 21：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 22：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 23：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 24：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 25：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 26：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 27：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 28：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 29：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 2：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 30：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 31：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 32：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 33：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 34：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 35：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 36：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 37：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 38：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 39：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 3：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 40：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 41：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 42：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 43：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 44：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 4：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 5：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 6：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 7：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 8：43 个栅格图像对象，视觉信息/图中文字未完整转录；Page 9：43 个栅格图像对象，视觉信息/图中文字未完整转录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/11.18-Maritime-Arbitration-Presentation.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核；正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/Class 10 Mayer The_Dynamics_of_Conflict_A_Guide_to_Engagement_and..._----_(Chapter_10_Mediation).pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/Class 10 Reyes 2026 ADR Support_26_11_16_17_57_56.pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/Class 10_Slides_Mediation (as uploaded).pdf | 待审核 | 正文出现个人或校内邮箱地址；正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/Class_10_Presentations_reviewed.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/Group 17_presentation.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/同传转写导出_20261128_2102/6328-Lec10（下）.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/同传转写导出_20261128_2102/6328-lec10（上）.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/Case study-note.docx | 部分转换 | word/document.xml：图片/图形信息未完整提取，需查看原文件 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/Class 11 Presentations.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/Class 11 Slides.pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/Class_11_Slides_中文完整翻译.pdf | 部分转换 | PDF 含嵌入附件，未转换附件内容；Page 1：存在 2 个矢量绘图对象，图表/连线/版面语义需人工核验 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/Class_11_Team_Sian_notes.pdf | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/Court of Appeal case how to read inconsistent incorporated contract clauses.pdf | 部分转换 | Page 10：存在 3 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 11：存在 3 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 12：存在 21 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 13：存在 16 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 14：存在 23 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 15：存在 3 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 1：1 个栅格图像对象，视觉信息/图中文字未完整转录；Page 1：存在 27 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 2：存在 15 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 3：存在 12 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 4：存在 3 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 5：存在 8 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 6：存在 21 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 7：存在 24 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 8：存在 22 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 9：存在 19 个矢量绘图对象，图表/连线/版面语义需人工核验 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/Evaluation.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；正文出现个人或校内邮箱地址；正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/Group_work_student_group_allocation.xlsx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核；考试内容或学生身份/分组信息；须隐私及使用权限审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/Task-费用计算.docx | 部分转换 | word/document.xml：图片/图形信息未完整提取，需查看原文件 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/可能使用的计算资料/SIAC-Arbitration-Costs-2025.pdf | 部分转换 | Page 1：1 个栅格图像对象，视觉信息/图中文字未完整转录；Page 1：存在 146 个矢量绘图对象，图表/连线/版面语义需人工核验；Page 2：存在 116 个矢量绘图对象，图表/连线/版面语义需人工核验 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/同传转写导出_20261128_2103/lec11-6328-1 (1).docx | 待审核 | 正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/.miktex/config/miktex/config/issues.json | 跳过 | 辅助图像/字体/代码/构建数据；非独立课程文本 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/Class1_Class8_课程材料.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/Class9_Translation.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/Class_9_Presentations_pink_amendments.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/Cover page.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；正文出现学生身份字段；考试内容或学生身份/分组信息；须隐私及使用权限审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/Group16_CSH_Enforcement_Process.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/Group16_CSH_Legal_Check.md | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/Group16_CSH_Slide_Notes.md | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/Group16_CSH_Slides_Review.pdf | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/__pycache__/content.cpython-313.pyc | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/build_deck.py | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/contact_sheet.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/content.py | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/embed_fonts.py | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/export_powerpoint.ps1 | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/font_status.json | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/fonts/OpenSans-Bold.ttf | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/fonts/OpenSans-Regular.ttf | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/fonts/OpenSans.ttf | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/fonts/Urbanist-ExtraBold.ttf | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/fonts/Urbanist.ttf | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/layout_metrics.json | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/powerpoint_bounds.json | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/rendered/slide_01.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/rendered/slide_02.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/rendered/slide_03.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/rendered/slide_04.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/rendered/slide_05.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/rendered/slide_06.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/rendered/slide_07.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/rendered/slide_08.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/validate_deliverables.py | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/validation_result.json | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/verified_embedded_fonts.json | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_build/verify_embedded.ps1 | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/contact_sheet.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/page_01.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/page_02.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/page_03.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/page_04.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/page_05.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/page_06.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/page_07.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/page_08.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/page_09.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/page_10.png | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/_template_preview/text.txt | 跳过 | 字体、缓存、构建/渲染或模板预览产物，无独立课程原文价值 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/其他组员的部分.pdf | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；正文出现疑似学生编号；正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/初稿/初稿V1.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/初稿/口述稿V2-带翻页.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/初稿/口述稿V2.docx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/初稿/我的部分ppt V1.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/6328/初稿/我的部分ppt V2.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；幻灯片正文标有学生小组编号，可能含成员姓名，须隐私审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/Class9_Translation.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/Class_9_Presentations_pink_amendments.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/Cover page.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/LLAW6328 Instructions for take-home exam (1).pdf | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文；正文出现个人或校内邮箱地址；正文出现学生身份字段；考试内容或学生身份/分组信息；须隐私及使用权限审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/作业/LLAW6338 Lec 6 New.pptx | 待审核 | 小组/作业材料可能含学生姓名及未授权作品，待审核后释放正文 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/幻灯片合集/Class 1 Slides as uploaded (2026).pdf | 待审核 | 正文匹配学生分组表中的姓名；不保存匹配内容，待隐私审核；正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/幻灯片合集/Class 2 2026 Slides - The types of maritime contracts that provide for arbitration.pdf | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/幻灯片合集/Class 3 Slides as uploaded Where are maritime arbitrations being heard and under what law.pdf | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/幻灯片合集/Class 4 Slides as uploaded The procedural rules, guidelines etc.pdf | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/幻灯片合集/Class 5 22 Octber 2026 as uploaded.pdf | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/幻灯片合集/Class 6 Slides Time as uploaded.pdf | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/幻灯片合集/Class 7# Slides Security as correctly uploaded .pdf | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/幻灯片合集/Class 8_Slides as uploaded .pdf | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/幻灯片合集/Class 9_Slides As Uploaded.pdf | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/笔记/3.LLAW6328_Class3_课后复习笔记_录音Reading整合版.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/笔记/LLAW6328_Class1-9_完整中英对照复习笔记.docx | 待审核 | 正文存在版权、保密或用途限制提示；需人工判定适用范围 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/考试/LLAW6328 Instructions for take-home exam.pdf | 待审核 | 正文出现个人或校内邮箱地址；正文出现学生身份字段；考试内容或学生身份/分组信息；须隐私及使用权限审核 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/同传转写导出_20261003_2314.zip!/仲裁地法律适用研讨会.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC03/同传转写导出_20261003_2314.zip!/海事仲裁统计数据研讨.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC04/同传转写导出_20261008_1609.zip!/仲裁地法律适用研讨会.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC04/同传转写导出_20261008_1609.zip!/海事仲裁统计数据研讨.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/同传转写导出_20261119_0335.zip!/仲裁机构规则研讨交流.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC05/同传转写导出_20261119_0335.zip!/职场嘉宾职业分享会.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC06/同传转写导出_20261119_0347.zip!/紧急仲裁机制讲解.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC06/同传转写导出_20261119_0347.zip!/船东互保协会发展历程.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC07/同传转写导出_20261119_0355.zip!/Tiger Gri案海牙规则甲板货时效解析.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC07/同传转写导出_20261119_0355.zip!/海事法律与保险行业交流.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC07/同传转写导出_20261119_0355.zip!/船舶扣押法律问题研讨.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC09/同传转写导出_20261119_0422.zip!/航运合同仲裁相关要点.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/LEC09/同传转写导出_20261119_0422.zip!/香港仲裁裁决上诉规则解析.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/同传转写导出_20261128_2102.zip!/6328-lec10.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec10/同传转写导出_20261128_2102.zip!/海事调解与仲裁研讨.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/同传转写导出_20261128_2103.zip!/lec11-6328.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |
| 6328-Maritime Arbitration Law/6328-Maritime Arbitration Law/Lec11/同传转写导出_20261128_2103.zip!/合同仲裁条款适用研讨.docx | 重复 | 文件字节 SHA-256 完全相同；沿用对应转换/审核记录 |

## 需要人工处理

1. 审核待审核材料的学生信息、录音及受限文本使用许可，获准后再释放完整原文。
2. 对图像、矢量图及 SmartArt、复杂表格和数学公式逐页核对；需要 OCR 的页必须 OCR 后对照原图，保留误差说明。
3. DOCX 页数取自文档缓存，不保证与特定 Word 环境排版一致；复杂编号和合并单元格需对照原文。
4. 自动核验检查结构覆盖及文本节点，不能替代全部页面的人工视觉校对；“完整转换”表示自动检查范围内无已知缺口。

## 最终 Git 与源文件保护检查

见 [FINAL_VERIFICATION.json](FINAL_VERIFICATION.json)，记录源文件哈希、增加/修改/删除/重命名检查和 Markdown 链接检查。分支 ai-readable-conversion，仅提交 AI_READABLE 路径；不修改仓库可见性或权限、不修改原 README。


## 扫描候选页视觉复核与补充质量检查

检测出 4 个文字稀少页，均已渲染并查看原页：LEC03 Group 4 PDF 第 1 页是含学生姓名的整页图片封面，保持待审核且未公开 OCR 文本；LEC03 maritime arbitration in China 第 37 页是结束页；LEC05 Group 9 第 13、23 页是短标题分隔页，主要标题已有文字层。后三页不是整页扫描遗漏。图片内其他内容依然列作提取缺口；不宣称已完成 OCR。

全部 60 个 DOCX 和 17 个 PPTX 试提取覆盖 42,717 个文本节点，无缺失节点定位；PPTX 演讲者备注部件累计检查 1,084 个文本节点（含备注占位符）。所有 ZIP 逐成员 CRC32 通过；共 17 个成员。各节索引补充链接到幻灯片合集及明确关联课次的笔记/作业，避免遗漏跨目录材料。

待审核数量按去重后的独立文件统计；重复条目另列，并继承主文件审核/转换状态。未执行人工逐字校对，未对待审核资料取得公开传播许可；本次结果保留这些未完成事项供 PR 审核。

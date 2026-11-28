"""User-supplied ChatGPT course specification, received 2026-11-29.
Legal summaries are supplied course content, not newly researched propositions.
"""
MODULES=[('M01','争议解决机制','Dispute Resolution Mechanisms','为什么选择仲裁？谁必须接受仲裁？',['01','02']),('M02','仲裁制度选择','Arbitration Framework Selection','在哪里仲裁？按照什么规则？由谁审理？',['03','04','05']),('M03','仲裁程序运行','Arbitral Proceedings','如何及时、有效地启动并进行仲裁？',['06']),('M04','权利与财产保护','Protection of Rights and Assets','如何保护实体请求、程序权利及最终受偿能力？',['07','08']),('M05','裁决与争议终结','Awards and Dispute Resolution Outcomes','如何挑战、认可、执行仲裁裁决，或者提前解决争议？',['09','10']),('M06','商业实践与综合应用','Commercial Practice and Integrated Application','如何根据客户的商业利益设计合适的争议解决方案？',['11','12'])]
QUESTIONS={'01':'为什么选择仲裁？仲裁的法律效力从何而来？','02':'仲裁协议是否有效、覆盖什么争议、约束哪些人？','03':'在哪里仲裁？哪些法律分别适用？','04':'选择哪套仲裁规则和程序才能满足客户需求？','05':'如何选择、任命及监督适当的仲裁员？','06':'如何防止请求权因时效届满而消灭？','07':'如何确保海事请求最终获得赔偿？','08':'仲裁过程中如何保护资产、证据及程序权利？','09':'如何挑战仲裁裁决？如何将裁决转化为实际受偿？','10':'如何通过调解更有效地解决海事争议？','11':'如何针对客户商业利益设计法律及争议解决方案？','12':'如何将多个法律制度应用于具体商业事实？'}
# id | Chinese title | English title | verbatim supplied points (semicolon separated)
TREE=r'''
T01.01|常见争议解决方式|Dispute resolution methods|谈判（Negotiation）；调解（Mediation）；专家决定（Expert Determination）；仲裁（Arbitration）；诉讼（Litigation）；比较第三方角色、结果约束力、保密性、成本及跨境执行。
T01.02|为什么选择仲裁|Reasons for arbitration|当事人同意（Party Consent）；当事人自治（Party Autonomy）；程序灵活性（Procedural Flexibility）；仲裁员专业性；保密性与非公开性；跨境执行能力；仲裁并非必然比诉讼便宜。
T01.03|仲裁制度三大支柱|Three pillars of arbitration|1958年纽约公约（New York Convention）：国际认可与执行框架。；UNCITRAL示范法（Model Law）：国内仲裁立法的示范文本。；UNCITRAL仲裁规则（Arbitration Rules）：当事人可以选择的程序规则。；三者性质及法律效力不同，不得混淆。
T01.04|仲裁的组织模式|Forms of arbitration|临时仲裁（Ad Hoc Arbitration）；机构仲裁（Institutional Arbitration）；任命机构（Appointing Authority）；仲裁管理机构（Administering Institution）
T01.05|海事仲裁的特殊性|Features of maritime arbitration|海事专业知识；BIMCO标准合同；多层租船合同结构；提单流转与第三方；临时仲裁传统；P&I Club的实务作用
T02.01|仲裁协议的基础|Arbitration agreement essentials|当事人同意；仲裁协议的形式；仲裁协议的范围；纽约公约Article II；Model Law Article 7；香港仲裁条例s.19
T02.02|仲裁协议的独立性与管辖权|Separability and competence-competence|独立性原则（Separability）；管辖权自裁原则（Competence-Competence）；管辖权异议；Model Law Article 16；主合同无效不当然导致仲裁协议无效。
T02.03|海事合同结构|Maritime contract structures|航次租船（Voyage Charter）；定期租船（Time Charter）；光船租赁（Bareboat Charter）；船舶建造合同（Shipbuilding Contract）；货物运输合同（Carriage of Goods）；海事保险合同（Marine Insurance）
T02.04|提单的性质与功能|Nature and functions of bills of lading|收货凭证（Receipt）；物权凭证（Document of Title）；运输合同的证明（Evidence of Contract of Carriage）；指示提单（Order Bill）；记名提单（Straight Bill）；海运单（Sea Waybill）；提单权利义务的转移
T02.05|租船合同仲裁条款如何进入提单|Incorporation of arbitration clauses|援引纳入（Incorporation by Reference）；一般性援引（General Incorporation）；特定援引（Specific Incorporation）；提单受让人；OCBC v Kai Sen；Thomas v Portsea；在英国法及相关香港判例的提单语境中，一般性援引通常不足以纳入租船合同的仲裁条款，需要分析具体措辞及适用法律。
T02.06|合同相对性及第三方|Privity and third parties|合同相对性（Privity of Contract）；Himalaya条款；循环赔偿条款（Circular Indemnity）；分包商保护；受益附负担原则（Benefit and Burden）
T02.07|冲突合同条款的解释|Conflicting contractual provisions|Recap与Rider；特别约定与标准条款；整体解释合同；尽可能协调不同条款；无法协调时判断具体约定与一般性条款的优先关系；Septo Trading v Tintrade；Shagang v Daewoo；不得仅凭条款排列先后决定效力。
T02.08|仲裁协议与法院诉讼|Arbitration agreements and court proceedings|强制中止诉讼（Mandatory Stay）；纽约公约Article II(3)；Model Law Article 8；香港仲裁条例s.20；英国仲裁法s.9
T02.09|前置争议解决条件|Pre-arbitration conditions|协商或调解的前置条件；管辖权（Jurisdiction）；可受理性（Admissibility）；C v D
T03.01|四个法律坐标|Four legal coordinates|合同实体准据法（Governing Law of the Contract）；仲裁协议准据法（Law Governing the Arbitration Agreement）；仲裁地法（Lex Arbitri）；实际开庭地点（Venue）；另外独立识别当事人约定的仲裁程序规则（Arbitration Rules）。；合同实体法、仲裁协议法、仲裁地法和程序规则并非同一概念。
T03.02|仲裁地的法律功能|Legal functions of the seat|仲裁的法律所在地（Juridical Seat）；程序法；监督法院；裁决撤销；司法协助；裁决的跨境执行属性
T03.03|仲裁地选择|Choosing a seat|伦敦：成熟海事市场、英国海事法律、专业仲裁员、地理距离及费用问题。；香港：普通法制度、内地保全安排、裁决互执、HKMAG。；新加坡：SCMA、SIAC、亚洲区域便利及海事专业服务。；中国内地：仲裁制度改革、CMAC、特殊临时仲裁。；其他海事仲裁中心。
T03.04|仲裁市场统计|Arbitration market statistics|Reference；Appointment；Case；Award；Survey与实际案件数量的区别；不同统计口径不能直接比较。
T03.05|中国仲裁法改革|PRC arbitration law reform|仲裁协议有效性；独立性原则；管辖权自裁；第81条：仲裁地制度；第82条：符合特定条件的临时仲裁；第86条：相关开放安排；第27、30、31条作为关联检索入口；新法生效日期：2026年3月1日。具体条文适用须核验正式文本。
T03.06|英国2025年仲裁法改革|UK Arbitration Act 2025 reform|新增s.6A：仲裁协议准据法；注意与旧判例及过渡安排的关系。；主合同法律选择不应被自动视为明确选择仲裁协议准据法。；注意法定默认规则及适用例外。
T03.07|BIMCO争议解决条款|BIMCO dispute resolution clauses|法律选择；仲裁地选择；规则选择；仲裁员任命；小额索赔安排；调解安排
T04.01|主要海事仲裁协会与机构|Maritime arbitration bodies|LMAA；HKMAG；SCMA；CMAC；SMA；ARIAS Asia
T04.02|综合仲裁机构|General arbitration institutions|HKIAC；SIAC；ICC；LCIA
T04.03|仲裁规则的法律地位|Legal status of arbitration rules|当事人仲裁协议；纳入合同的仲裁规则；仲裁地法的强制性规定；仲裁庭程序管理权；软法及指引；不得将机构规则直接等同于国家法律。
T04.04|不同程序|Procedural tracks|普通程序（Regular Procedure）；小额索赔程序（Small Claims Procedure）；中等金额索赔程序（Intermediate Claims Procedure）；快速程序（Expedited Procedure）；简化程序（Streamlined Procedure）；紧急仲裁（Emergency Arbitration）
T04.05|多合同与多方争议|Multiple contracts and parties|合并仲裁（Consolidation）；并行审理（Concurrent Hearings）；第三方加入（Joinder）；多合同启动仲裁；共同仲裁员与兼容的仲裁条款；具体是否允许及条件应按所选规则判断。
T04.06|仲裁费用|Arbitration costs|立案费（Filing Fee）；管理费（Administration Fee）；仲裁员费（Arbitrator's Fee）；按争议金额收费（Ad Valorem）；按小时收费（Hourly Rate）；固定费用（Fixed Fee）；仲裁费用预缴（Advance on Costs）；律师费、专家费、听证费及其他费用
T04.07|成本相称性|Cost proportionality|请求金额与程序成本；独任仲裁员与三人仲裁庭；书面审理与口头听证；程序复杂程度；P&I Club的商业考虑
T04.08|HKMAG小额索赔程序|HKMAG Small Claims Procedure|必须有当事人同意。；根据课程案例笔记，未另行约定金额时，默认请求及反请求分别不超过100,000美元，不含利息及费用。；独任仲裁员；主要采用书面程序；专门的收费与程序安排；不得单方强制替换原仲裁安排。；正式引用前核对HKMAG Small Claims Procedure 2021 Rule 1(a)。
T05.01|仲裁员选择|Selecting arbitrators|法律专业知识；海事实务经验；技术知识；语言能力；收费及时间安排
T05.02|仲裁庭组成|Composition of the tribunal|独任仲裁员（Sole Arbitrator）；两名仲裁员；三人仲裁庭；公断人（Umpire）；首席仲裁员（Presiding Arbitrator）
T05.03|任命机制|Appointment mechanisms|当事人约定；适用仲裁规则；任命机构；香港仲裁条例ss.23–24；当事人不配合时的组庭机制
T05.04|独立性与公正性|Independence and impartiality|Independence；Impartiality；Open Mind；Apparent Bias；Fair-minded and Informed Observer
T05.05|披露义务|Disclosure duties|重复任命；既有商业关系；利益冲突；行业惯例；IBA利益冲突指引及脚注3；LMAA Advice on Ethics；Halliburton v Chubb；英国仲裁法s.23A；披露不足不自动等同于实际偏颇或表面偏颇。
T05.06|仲裁员挑战与撤换|Challenge and removal|合理怀疑；挑战期限与程序；当事人是否及时提出异议；Model Law Articles 12–14；香港仲裁条例ss.25–27；英国仲裁法s.24；V & N v K
T05.07|仲裁员豁免|Arbitrator immunity|仲裁员履行裁判职能的豁免；恶意等例外；是否能够强制仲裁员作证；Song Lihua v Lee Chee Hon；英国仲裁法s.29
T06.01|法定时效与合同期限|Limitation and contractual time bars|Limitation Period；Contractual Time Bar；香港仲裁条例s.14；香港Limitation Ordinance Cap.347
T06.02|海牙及海牙—维斯比规则|Hague and Hague-Visby time limits|Hague Rules；Hague-Visby Rules；Article III rule 6；一年期限；交货日期或应当交货日期；Article X适用范围
T06.03|公约适用与例外|Convention scope and exceptions|Clause Paramount；Misdelivery；Post-discharge Misdelivery；Deck Cargo；Article I(c)；The Giant Ace；The Alion；The Taikoo Brilliance
T06.04|如何中断或延长时效|Preserving claims in time|有效启动实体程序；时效延长协议（Tolling Agreement）；Waiver；Estoppel；老师强调不能轻易依赖事后补救，应确保及时有效启动。
T06.05|仲裁启动|Commencement of arbitration|Notice of Arbitration；Request for Arbitration；临时仲裁与机构仲裁的通知对象；送达地址与收件时间；香港仲裁条例ss.10、49；Model Law Articles 3、21；相关合同及仲裁规则
T06.06|当事人不参与仲裁|Non-participation and default|Default；Party Non-participation；程序通知；陈述机会；仲裁庭继续程序及审查证据；香港仲裁条例s.53；缺席不自动等于对方承认全部请求。
T06.07|紧急仲裁|Emergency arbitration|仲裁庭尚未成立时的紧急救济；紧急仲裁员；法院救济；香港仲裁条例ss.22A–22B；英国仲裁法s.41A；具体机构规则
T07.01|扣船的法律目的|Purposes of ship arrest|建立海事管辖权；取得实体请求担保；实现海事债权；1952年及1999年国际扣船公约
T07.02|对物诉讼及对人诉讼|Actions in rem and in personam|Action in Rem；Action in Personam；Maritime Claim；Maritime Lien；Admiralty Jurisdiction
T07.03|香港扣船资格|Hong Kong arrest eligibility|High Court Ordinance Cap.4 s.12A；High Court Ordinance Cap.4 s.12B；海事请求类型；Relevant Person；请求权产生时的法律关系；提起对物诉讼时的所有权或光船租赁关系；必须区分两个时间点及不同海事请求类别，不得对全部扣船情况机械套用s.12B(4)。
T07.04|可以扣哪艘船|Which ship may be arrested|Offending Ship；Sister Ship；Beneficial Ownership；Bareboat Charter；Time Charter；单船公司结构；Associated Ship；集团内其他公司的船舶不当然属于可扣押的姊妹船。
T07.05|香港扣船程序|Hong Kong arrest procedure|Rules of High Court Order 75；Writ in Rem；Warrant of Arrest；Affidavit；Caveat Against Arrest；Caveat Against Release；Court-ordered Sale
T07.06|错误扣船及过高担保|Wrongful arrest and excessive security|Wrongful Arrest；Malice；Crassa Negligentia；Excessive Security；Reasonably Arguable Best Case；The Evangelismos；The Hong Ming '64；The Jimrise '65；The Moschanthy；The Hua Tian Long
T07.07|P&I Club担保函|P&I Club letters of undertaking|Letter of Undertaking（LOU）；担保金额；付款条件；裁决或判决；放弃扣船或释放船舶；担保不等于承认责任
T07.08|扣船与仲裁的衔接|Arrest and arbitration|香港仲裁条例s.20(6)–(7)；中止实体法院诉讼；保留船舶或替代担保；The Taikoo Brilliance；The Kombos；单纯为了获得担保而扣船，不当然等于有效启动实体仲裁或中断时效。
T07.09|其他法域的扣船制度|Arrest in other jurisdictions|中国内地海事请求保全；Counter-security；美国Supplemental Rules B、C、D；南非Associated Ship Arrest；Deemed Ownership；Bunker Arrest；不同法域的扣押对象、管辖基础及反担保要求必须分别判断。
T08.01|强制中止诉讼|Mandatory stays|Mandatory Stay；纽约公约Article II；Model Law Article 8；香港仲裁条例s.20；英国仲裁法s.9
T08.02|仲裁庭临时措施|Tribunal interim measures|保持现状；防止损害；保存资产；保存证据；Model Law Article 17；香港仲裁条例s.35
T08.03|临时措施的审查标准|Tests for interim measures|Model Law Article 17A；损害能否通过损害赔偿充分补救；双方损害衡量；实体请求获得支持的合理可能性；注意不同措施及适用规则的特殊要求。
T08.04|初步命令|Preliminary orders|Preliminary Order；Model Law Articles 17B–17C；避免提前通知导致措施落空；临时性及程序保障；与一般临时措施的区别
T08.05|禁令类型|Types of injunction|Freezing Injunction；Mandatory Injunction；Anti-suit Injunction；Mareva Injunction；禁诉令针对诉讼当事人，而不是直接命令外国法院。
T08.06|英港仲裁庭及法院权力比较|Hong Kong and English powers|香港：仲裁条例ss.35–45；s.21法院临时措施；s.61仲裁庭命令执行；英国：Arbitration Act s.38；s.39 Provisional Awards；s.44 Court Support；2025年修订涉及第三方及紧急仲裁相关支持。；香港仲裁庭默认临时措施权与英国临时仲裁庭的法定权力并不相同。具体还应分析当事人赋权及适用规则。
T08.07|内地—香港仲裁保全安排|Mainland–Hong Kong interim measures arrangement|2019年保全安排；香港仲裁地；合资格仲裁机构；管理仲裁与纯临时仲裁；HKMAG Administered Arbitration；财产保全；证据保全；行为保全；不能将所有香港仲裁都视为自动享有该安排。
T08.08|费用担保|Security for costs|Security for Costs；香港仲裁条例s.56；英国仲裁法s.38(3)；申请人偿付能力及费用追索风险；与实体请求担保区别；不能仅凭申请人为外国公司而要求费用担保。
T08.09|海事保险与第三方诉讼|Marine insurance and third-party proceedings|Pay to be Paid；Benefit and Burden；UniCredit v RusChemAlliance；Linde v RusChemAlliance；Trico Maritime；The Prestige (No 2)
T09.01|裁决后的商业判断|Commercial assessment after an award|是否已有担保；LOU付款条件；债务人资产所在地；债务人偿付能力；执行成本
T09.02|裁决审查的两种管辖|Primary and secondary jurisdiction|Primary Jurisdiction；Secondary Jurisdiction；仲裁地法院；执行地法院
T09.03|三类裁决挑战|Three forms of award review|Setting Aside；Refusal of Recognition and Enforcement；Appeal on a Point of Law；三者适用法院、法律依据及法律效果不同。
T09.04|纽约公约|New York Convention enforcement|Article III：原则上认可执行；Article IV：申请文件；Article V：拒绝执行事由；Article VI：暂缓执行及担保
T09.05|香港撤销制度|Setting aside in Hong Kong|Cap.609 s.81；Model Law Article 34；仲裁协议效力；正当程序；超出仲裁范围；仲裁庭组成及程序；可仲裁性；公共政策
T09.06|香港法律问题上诉|Appeals on law in Hong Kong|Schedule 2；Opt-in；HKMAG Terms 2021 para.26；法律问题上诉许可；CI v IU；英国实体法问题的处理
T09.07|英国裁决挑战|English award challenges|s.67：实体管辖权；s.68：严重程序不当；s.69：法律问题上诉；2025年仲裁法修订；Sharp v Viterra
T09.08|香港执行四种路径|Four Hong Kong enforcement routes|Convention Awards；Mainland Awards；Macao Awards；Other Awards；香港仲裁条例Part 10
T09.09|内地与香港裁决互执|Mainland–Hong Kong award enforcement|1999年相互执行安排；2020年补充安排；管辖法院；申请文件；中文译本；财产保全；拒绝执行事由；两地执行与不得重复受偿；Group 15：内地CMAC裁决在香港执行；Group 16：香港船舶建造合同裁决在内地执行
T09.10|前置程序与可受理性|Preconditions and admissibility|Jurisdiction；Admissibility；C v D；未履行协商或调解前置程序不必然构成仲裁庭无管辖权。
T09.11|法律改革与咨询|Reform and consultation|英国2025年仲裁法；香港2026年仲裁条例咨询文件；区分已经生效的法律与尚未实施的改革建议。
T10.01|调解的性质|Nature of mediation|Mediation；中立第三方；非裁判性；当事人决定是否和解；和解协议的法律约束力
T10.02|香港调解法律框架|Hong Kong mediation law|Mediation Ordinance Cap.620；s.3：立法目的；s.4：调解的定义；s.8：保密
T10.03|调解类型|Types of mediation|Settlement Mediation；Evaluative Mediation；Therapeutic Mediation；Narrative Mediation；Transformative Mediation；Facilitative Mediation
T10.04|海事调解流程|Maritime mediation process|案件评估；准备；核实和解权限；Joint Session；Private Session；方案谈判；签署和解协议
T10.05|仲裁与调解结合|Combining arbitration and mediation|Med-Arb；Arb-Med；同一第三方承担不同角色的风险；保密信息与程序公平；多层次争议解决条款
T10.06|BIMCO调解条款|BIMCO mediation clauses|BIMCO Mediation Clause 2020；BIMCO Mediation/ADR Clause 2021；通知机制；调解与仲裁程序关系；不合理拒绝调解的潜在费用后果
T10.07|调解的商业价值与失败原因|Commercial value and mediation failure|成本；时间；商业关系；多方利益；缺乏和解权限；准备不足；错误估值；当事人态度
T10.08|谈判分析工具|Negotiation analysis tools|BATNA；BRATNA；WATNA；Reservation Value；ZOPA；Bargaining Range
T10.09|冲突的三个维度|Three dimensions of conflict|Cognitive Dimension；Emotional Dimension；Behavioral Dimension；来源：Mayer关于冲突及调解的阅读材料及Class10课件。
T10.10|国际调解及司法支持|International mediation and judicial support|Singapore Convention on Mediation；Churchill v Merthyr Tydfil；法院推动ADR；香港Practice Direction 31；IOMed；大湾区调解发展；新加坡海事调解
T11.01|签约前尽职调查|Pre-contract due diligence|Counterparty；公司注册地；公司结构；最终资产所在地；偿付能力；国有企业身份及有关风险
T11.02|合同风险控制|Contract risk management|Parent Company Guarantee；Refund Guarantee；Letter of Credit；单船公司；责任限制；担保与实际执行
T11.03|法律及仲裁条款设计|Designing law and arbitration clauses|合同准据法；仲裁协议准据法；仲裁地；仲裁规则；仲裁员人数；任命机制；仲裁语言；强制性法律与公共政策
T11.04|成本与效率|Cost and efficiency|小额索赔；快速程序；简化程序；独任仲裁员；书面审理；费用相称性
T11.05|多合同争议|Multi-contract disputes|合同兼容性；多合同仲裁；合并程序；并行听证；统一任命机制
T11.06|多层次争议解决|Tiered dispute resolution|Negotiation；Expert Determination；Mediation；Arbitration；前置条件的清晰性；时效保护
T11.07|合同争议发生后的补救|Post-dispute solutions|Supplemental Arbitration Agreement；解决仲裁条款冲突；保留权利；合意更改仲裁程序
T12.01|Case Study 1：全球经营的中国船东|Chinese shipowner trading globally|事实：中国船东全球经营，香港船旗，巴拿马注册单船公司，涉及提单争议解决条款。；船东利益与货方利益；船旗与仲裁地并不等同；公司结构与资产位置；提单法律适用；仲裁地选择；美国运输的强制性法律风险；BIMCO调解条款；关联：T02、T03、T07、T09、T10、T11。
T12.02|Case Study 2：法国货代与香港子公司|French NVOCC and Hong Kong subsidiary|事实：法国NVOCC货代拟设香港子公司并签发House Bills of Lading，希望隔离母公司责任。；公司独立人格；母公司责任与担保；谁是合同承运人；Himalaya条款；提单仲裁条款；客户与资产所在地；关联：T02、T03、T09、T11。
T12.03|Case Study 3：大型集装箱船建造合同|Container shipbuilding contract|事实：中国船厂建造大型集装箱船，代表船厂提供法律建议。；标准造船合同；建造地变化；NEWBUILDCON等合同；退款担保；技术争议；船级社专家决定；调解与仲裁结合；关联：T03、T04、T07、T09、T10、T11。
T12.04|Case Study 4：马达加斯加香料贸易|Madagascar spice trade|事实：农业合作社向法国买家出售香草及香料。；双方谈判能力；卖方与买方不同利益；标准商品贸易合同；仲裁成本；小额或快速程序；资产执行；关联：T03、T04、T09、T11。
T12.05|Case Study 5：十五份商品贸易合同|Fifteen commodity contracts|事实：瑞士卖方向马来西亚买方出售多批货物，15份合同约定伦敦ICC仲裁、瑞士法、三名仲裁员，存在数百万美元未付款。；多合同仲裁；Consolidation；Concurrent Hearings；仲裁员资格及人数；ICC与LMAA等规则比较；执行与成本；关联：T03、T04、T05、T06、T09。
T12.06|Case Study 6：Recap与Rider冲突|Conflicting recap and rider|事实：NYPE 1946租船合同，Recap第10项约定英国法、香港仲裁，Rider第45条约定英国法、LMAA伦敦仲裁。；整体合同解释；特别约定与一般条款冲突；Septo Trading；Shagang v Daewoo；香港仲裁地与LMAA规则能否协调；仲裁通知；仲裁员任命；HKMAG小额索赔程序；双方补充仲裁协议；香港仲裁地优先是现有学生笔记提出的分析方案，不是该课堂假设案例的正式法院裁判。采用HKMAG SCP须双方同意。；关联：T02、T03、T04、T05、T06。
T12.07|Case Study 7：海盗、赎金与共同海损|Piracy ransom and general average|事实：BPVOY 4租船合同、英国法、LMAA Terms 2021、四份提单，船舶遭海盗扣留，船东支付赎金并宣布共同海损。；General Average；租船合同与提单关系；仲裁协议援引；多方当事人；仲裁员及程序安排；合同解释；具体问题应链接老师课件第15页，不得将本摘要当成完整题干。；关联：T02、T03、T04、T05、T06、T11。
T12.08|Additional Case：仲裁费用比较|Comparing arbitration costs|比较SIAC、ICC、LCIA、SCMA、LMAA。；70,000美元；300,000美元；1,500,000美元；其他老师课件第16页规定金额；独任与三人仲裁庭；普通与特别程序；收费模式、汇率、估算假设及程序适用性；来源：Class11 Slides第16页及Task-费用计算。；老师强调综合案例可能存在多个合理方案，论证理由与结论同样重要。
'''
CASES=r'''
OCBC Wing Hang Bank v Kai Sen Shipping|[2020] HKCFI 375|提单援引、保护性仲裁|一般性援引通常不足以纳入租船合同仲裁条款；保护性启动仲裁不当然意味着接受管辖|02,03,06|Class2|OCBC,Kai Sen
Thomas v Portsea||提单一般性援引|提单语境下通常需要具体援引仲裁条款|02|Class2|Portsea
Shagang v Daewoo|[2015] EWHC 194 (Comm)|香港与伦敦仲裁冲突|结合整个合同及具体约定判断仲裁条款|02,03,12|Class11案例笔记|Shagang,Daewoo
Septo Trading v Tintrade|[2021] EWCA Civ 718|Recap与标准条款冲突|尽可能协调合同条款，无法协调时分析特别约定与被援引条款的优先关系|02,12|Class11判决文件|Septo,Tintrade
Halliburton v Chubb|[2020] UKSC 48|重复任命、披露|披露义务与表面偏颇分别判断，并考虑行业惯例|05|Class5|Halliburton,Chubb
V & N v K|[2025] EWHC 1423 (Comm)|同一律所重复任命|重复任命及未披露不必然构成偏颇|05|Class5|V & N,1423
Song Lihua v Lee Chee Hon|[2023] HKCFI 1954|强制仲裁员作证|仲裁员就履行裁判职能享有相应司法豁免|05|Class5|Song Lihua,Lee Chee Hon
FIMBank v KCH Shipping (The Giant Ace)|[2024] UKSC 38|卸货后错误交货|海牙—维斯比规则一年期限可以适用于卸货后的错误交货|06|Class6|Giant Ace,FIMBank
Tanga Pharmaceuticals v Emirates Shipping Line (The Alion)|[2025] EWHC 368 (Comm)|短期合同索赔期限|分析Clause Paramount、公约强制性和冲突合同条款|02,06|Class6|Alion,Tanga
Batavia Eximp v Pedregal Maritime (The Taikoo Brilliance)|[2026] EWCA Civ 1158|扣船、一年时效、甲板货|单纯为担保而扣船不等于启动实体索赔程序；甲板货例外涉及合同声明及实际装载条件|06,07|Class6、Class7|Taikoo Brilliance,Batavia
The Evangelismos||错误扣船|误扣损害赔偿涉及恶意或严重过失的较高门槛|07|Class7|Evangelismos
The Hong Ming '64||错误扣船|撤销扣船令与损害赔偿的相关分析|07|Class7|Hong Ming
The Jimrise '65||错误扣船|错误扣船相关标准|07|Class7|Jimrise
The Moschanthy||担保金额|合理可争辩的最佳案情及担保金额|07|Class7|Moschanthy
The Hua Tian Long||过高担保|海事担保金额的合理性|07|Class7|Hua Tian Long
The Kombos|[2014] HKCU 1698|裁决后扣船|已取得未获偿裁决后仍可能依法通过扣船取得保障|07,09|Class7|Kombos
UniCredit v RusChemAlliance|[2024] UKSC 30|外国仲裁地、禁诉令|英国法院可在特定条件下支持外国仲裁地的仲裁协议|03,08|Class8|UniCredit
Linde v RusChemAlliance|[2023] HKCFI 2409|外国诉讼、制裁|香港法院支持仲裁协议的禁诉救济|08|Class8|Linde
London Steam-Ship Owners' Mutual Insurance Association v Trico Maritime|[2024] EWHC 884 (Comm)|P&I Club、第三方保险请求|分析合同受益及相应仲裁义务|02,08|Class8|Trico
Kingdom of Spain v London Steam-Ship Owners' Mutual Insurance Association (The Prestige No 2)|[2026] UKSC 36|第三方合同利益、仲裁义务|受益附负担原则|02,08|Class8|Prestige
C v D|[2023] HKCFA 16|未履行仲裁前协商|区分管辖权与可受理性|02,09,10|Class9|C v D
CI v IU|[2025] HKCFI 4397|香港仲裁、英国实体法、法律问题上诉|分析Schedule 2、外国法问题及上诉许可门槛|03,09|Class9|CI v IU
Sharp Corp v Viterra BV|[2024] UKSC 14|法律问题上诉|不得借法律问题上诉重新认定事实或扩大原争议|09|Class9|Sharp,Viterra
Churchill v Merthyr Tydfil|[2023] EWCA Civ 1416|法院推动ADR|法院可在比例性及司法救济权保障的条件下推动ADR|10|Class10|Churchill
'''
LAWS=r'''
New York Convention|Art. II|仲裁协议及中止诉讼|01,02,08
New York Convention|Arts. III–IV|裁决认可执行及申请文件|09
New York Convention|Arts. V–VI|拒绝执行及暂缓执行|09
Model Law|Art. 3|书面通信送达|06
Model Law|Arts. 7–9|仲裁协议、中止诉讼、法院临时措施|02,08
Model Law|Arts. 10–14|仲裁庭组成、任命及挑战|05
Model Law|Art. 16|管辖权自裁、独立性|02
Model Law|Arts. 17–17J|临时措施及初步命令|08
Model Law|Arts. 18–19|程序平等及程序规则|01,04
Model Law|Arts. 21、25|仲裁启动及当事人缺席|06
Model Law|Arts. 34–36|撤销、认可执行|09
Hong Kong Arbitration Ordinance Cap.609|s.10|书面通信接收|06
Cap.609|s.14|时效|06
Cap.609|s.19|仲裁协议定义与形式|02
Cap.609|s.20|法院中止诉讼及保留扣船担保|02,07,08
Cap.609|s.21|法院临时措施|08
Cap.609|ss.22A–22B|紧急仲裁救济|06,08
Cap.609|ss.23–24|仲裁员人数及任命|05
Cap.609|ss.25–27|仲裁员挑战及不能履职|05
Cap.609|ss.35–45|临时措施及初步命令|08
Cap.609|ss.46–47|公平程序与程序规则|04
Cap.609|s.49|仲裁启动|06
Cap.609|s.53|当事人缺席|06
Cap.609|s.56|费用担保|08
Cap.609|s.61|仲裁庭命令的执行|08
Cap.609|s.81|撤销裁决|09
Cap.609|Part 10，ss.84–98D|裁决执行制度|09
Cap.609|Schedule 2|选择适用的额外司法审查|09
High Court Ordinance Cap.4|ss.12A–12B|海事管辖及扣船资格|07
Rules of High Court Cap.4A|Order 75|扣船程序|07
Bills of Lading and Analogous Shipping Documents Ordinance Cap.440|相关条文|提单权利义务转移|02
Carriage of Goods by Sea Ordinance Cap.462|Hague-Visby Rules|海上货物运输责任|02,06
Limitation Ordinance Cap.347|相关条文|香港法定时效|06
Hague-Visby Rules|Art. I(c)|甲板货例外|06,07
Hague-Visby Rules|Art. III r.6|一年时效|06,07
Hague-Visby Rules|Art. III rr.6bis、8|追偿及责任减免相关问题|06
Hague-Visby Rules|Art. X|适用范围|02,06
UK Arbitration Act 1996 as amended|s.6A|仲裁协议准据法|03
UK Arbitration Act|s.9|中止法院诉讼|02,08
UK Arbitration Act|s.23A|披露义务|05
UK Arbitration Act|ss.24、29|仲裁员撤换及豁免|05
UK Arbitration Act|ss.38–39|仲裁庭权力及临时性裁决|08
UK Arbitration Act|ss.41A、44|紧急仲裁及法院支持|06,08
UK Arbitration Act|ss.67–69|裁决挑战及法律问题上诉|09
UK Carriage of Goods by Sea Act 1992|相关条文|提单权利义务|02
中国仲裁法|Arts.81–82|仲裁地与特殊临时仲裁|03,04
2019年内地—香港保全安排|相关条文|跨境仲裁保全|08
1999年内地—香港裁决互执安排|相关条文|裁决执行|09
2020年补充安排|相关条文|裁决互执及两地执行|09
Mediation Ordinance Cap.620|ss.3、4、8|调解目的、定义及保密|10
HKMAG Terms 2021|para.26|Schedule 2 opt-in|09
HKMAG Small Claims Procedure 2021|Rule 1(a)|小额索赔适用条件|04
BIMCO Mediation/ADR Clause 2021|相关条款|海事调解安排|10,11
'''
ISSUES=r'''
Bill of Lading、提单受让人|仲裁条款是否被有效纳入|T02.04,T02.05
Recap、Rider、冲突条款|合同整体解释及仲裁地|T02.07,T03
English Law、Hong Kong Arbitration|区分不同准据法及程序规则|T03.01,T03.02
Repeat Appointment、Disclosure|仲裁员披露与表面偏颇|T05.04,T05.05,T05.06
Misdelivery、One Year|海牙—维斯比规则一年期限|T06.02,T06.03
Arrest but no Arbitration|扣船是否中断实体请求时效|T06.04,T07.08
Time Charterer、Bunker Debt|有关责任人及扣船资格|T07.03,T07.04
Sister Ship、Associated Company|姊妹船与关联船区别|T07.04
LOU、P&I Club|海事请求担保及释放船舶|T07.07
Assets in Mainland China|内地—香港仲裁保全安排|T08.07
Foreign Court Proceedings|中止诉讼或禁诉令|T02.08,T08.05
Defaulting Respondent|送达、缺席及公平程序|T06.05,T06.06
No Prior Negotiation|管辖权与可受理性|T09.10
Hong Kong Award in Mainland|内地—香港裁决互执|T09.09
Error of English Law|法律问题上诉及Schedule 2|T09.06,T09.07
Small Claim|小额程序及成本相称性|T04.04,T04.08
Multiple Contracts|多合同仲裁及合并程序|T04.05
Draft Arbitration Clause|法律及仲裁制度选择|T11.03
Refusal to Mediate|调解条款、司法支持及费用|T10.06,T10.10
Expert Determination|多层次争议解决|T11.06
'''
DISTINCTIONS=r'''
Seat vs Venue|法律上的仲裁地与实际开庭地点。
Governing Law vs Lex Arbitri|合同实体法与仲裁程序法。
Law of Arbitration Agreement vs Arbitration Rules|决定仲裁协议法律效力的准据法与约定程序规则。
Model Law vs Arbitration Rules|国内立法示范文本与可约定的程序规则。
Appointing Authority vs Administering Institution|任命仲裁员与管理仲裁程序。
Ad Hoc vs Institutional Arbitration|临时仲裁与机构管理仲裁。
Jurisdiction vs Admissibility|仲裁庭有没有权审理与请求是否适宜被审理。
Independence vs Impartiality|独立性与公正性。
Disclosure vs Apparent Bias|披露义务与表面偏颇。
Limitation Period vs Contractual Time Bar|法定时效与合同期限。
Action in Rem vs Action in Personam|对物诉讼与对人诉讼。
Sister Ship vs Associated Ship|同一相关所有权下的姊妹船与特定法域允许的关联船。
Security for Claim vs Security for Costs|实体请求担保与费用担保。
Ship Arrest vs Freezing Injunction|海事特别扣押救济与一般财产冻结。
Interim Measure vs Preliminary Order|临时措施与防止措施落空的初步命令。
Setting Aside vs Refusal of Enforcement|撤销裁决与拒绝认可执行。
Primary Jurisdiction vs Secondary Jurisdiction|主要监督管辖与执行等次级管辖。
Interim Measures Arrangement vs Enforcement Arrangement|裁决前保全与裁决认可执行。
Mediation vs Arbitration|协助双方和解与作出有约束力的裁决。
'''
EDGES=[('T02','T03'),('T03','T04'),('T04','T05'),('T05','T06'),('T03','T08'),('T08','T09'),('T06','T07'),('T07','T09'),('T04','T10'),('T05','T10'),('T02','T10'),('T10','T09'),('T08','T02')]+[('T11',f'T{i:02}') for i in range(1,11)]
OFFICIAL={'Cap.609':'https://www.elegislation.gov.hk/hk/cap609','Cap.4':'https://www.elegislation.gov.hk/hk/cap4','Cap.4A':'https://www.elegislation.gov.hk/hk/cap4A','Cap.440':'https://www.elegislation.gov.hk/hk/cap440','Cap.462':'https://www.elegislation.gov.hk/hk/cap462','Cap.347':'https://www.elegislation.gov.hk/hk/cap347','Cap.620':'https://www.elegislation.gov.hk/hk/cap620','UK Arbitration':'https://www.legislation.gov.uk/ukpga/1996/23','UK Reform':'https://www.legislation.gov.uk/ukpga/2025/4','UK Carriage':'https://www.legislation.gov.uk/ukpga/1992/50','New York':'https://uncitral.un.org/en/texts/arbitration/conventions/foreign_arbitral_awards','Model Law':'https://uncitral.un.org/en/texts/arbitration/modellaw/commercial_arbitration','Arrangements':'https://www.doj.gov.hk/en/mainland_and_macao/','LMAA':'https://lmaa.london/the-lmaa-terms/','SCMA':'https://scma.org.sg/rules','HKIAC':'https://www.hkiac.org/'}
def lines(s):return [r.split('|') for r in s.strip().splitlines() if r.strip()]

TEACHERS=[('01','幻灯片合集/Class 1 Slides as uploaded (2026).pdf.md','13-34'),('02','LEC02/Slides.pdf.md','6-20,24-30,34-52'),('03','LEC03/Class 3 Slides as uploaded Where are maritime arbitrations being heard and under what law.pdf.md','全文'),('04','幻灯片合集/Class 4 Slides as uploaded The procedural rules, guidelines etc.pdf.md','全文'),('05','LEC05/Class 5 22 Octber 2026 as uploaded.pdf.md','27-78'),('06','LEC06/Class 6 Slides Time as uploaded.pdf.md','7-42'),('07','LEC07/Class 7# Slides Security as correctly uploaded .pdf.md','7-36'),('08','LEC08/Class 8_Slides added examples of clauses and highlights.pdf.md','全文'),('09','LEC09/Class 9_Slides As Uploaded.pdf.md','4-42'),('10','LEC10/Class 10_Slides_Mediation (as uploaded).pdf.md','6-49'),('11','LEC11/Class 11 Slides.pdf.md','4-16'),('12','LEC11/Class 11 Slides.pdf.md','4-16')]
MAPPING=r'''
[01]
LEC01/Clanchy Maritime Arbitration_26_09_17_14_32_47.pdf.md
LEC01/Course information.docx.md
LEC01/Dr. Neoh Slides Ciarb Logo The_Evolution_of_Arbitration_Law_From_UK_Origins_to_Global_Harmonization (12 Feb 2026).pdf.md
LEC02/Reading1-Clancy The Anatomy of international arbitration.pdf.md
LEC02/Reading1-中英互译.docx.md
[02]
LEC02/CLASS 2 Reading List.docx.md
LEC02/Case分析-OCBC_KaiSen.docx.md
LEC02/6328_Group 2_final version.pptx.md
LEC02/Pre-BIMCO Dispute Resolution 2.0.pptx.md
LEC02/Reading1-Clancy The Anatomy of international arbitration.pdf.md
LEC11/Case study-note.docx.md
LEC11/Court of Appeal case how to read inconsistent incorporated contract clauses.pdf.md
[03]
LEC03/CLASS 3 Reading List.docx.md
LEC03/Class 3 - SMA-Arbitrator-Vol-56-Number-1-July-2026.pdf.md
LEC03/Class 3 Presentations.docx.md
LEC03/Class3_3Files_Bilingual_Notes.docx.md
LEC03/Group 4-China Arbitration Law Reform.pdf.md
LEC03/LLAW6328_Class3_Required_Readings_Bilingual_Notes.docx.md
LEC03/LLAW6328_Class3_Slides_中英互译PPT.docx.md
LEC03/maritime arbitration in China (1).pdf.md
LEC03/同传转写导出/上半节课.docx.md
LEC03/同传转写导出/下半节课.docx.md
LEC04/0.课堂笔记.docx.md
LEC04/同传转写导出_20261008_1609/仲裁地法律适用研讨会.docx.md
LEC04/同传转写导出_20261008_1609/海事仲裁统计数据研讨.docx.md
笔记/3.LLAW6328_Class3_课后复习笔记_录音Reading整合版.docx.md
[04]
LEC04/CLASS 4 Reading List.docx.md
LEC04/Group 6 LMAA vs HKMAG.pptx.md
LEC04/g7-LMAA and SCMA Compared.pptx.md
LEC04/0.课堂笔记.docx.md
LEC05/Class 5 (ASIA) ARIAS Arbitration Rules (2025) Draft July 2025.docx.md
LEC05/Group 9-ARIAS Asia.pdf.md
LEC08/Group 14 – CMAC v LMAA rules.pptx.md
LEC11/Task-费用计算.docx.md
LEC11/可能使用的计算资料/SIAC-Arbitration-Costs-2025.pdf.md
LEC11/Class 11_Reading.docx.md
LEC11/Case study-note.docx.md
[05]
LEC05/CLASS 5 Reading List.docx.md
LEC05/Class 5 Presentations.docx.md
LEC05/Group 8_ComparisonTable.docx.md
LEC05/Group8_ENv.HK_Slides.pptx.md
LEC05/Group 9-ARIAS Asia.pdf.md
LEC05/预习笔记.docx.md
LEC05/同传转写导出_20261119_0335/Class5 录音 (1).docx.md
LEC05/同传转写导出_20261119_0335/Class5 录音 (2).docx.md
[06]
LEC06/CLASS 6_Reading_List.docx.md
LEC06/Group 10 ― Commencing Maritime Arbitration.pptx.md
LEC06/Class 6 Group 11 - Emergency Arbitration by Sandra Quintaje  Gu Lifei.pptx.md
LEC06/同传转写导出_20261119_0347/Class6-录音转写 (1).docx.md
LEC06/同传转写导出_20261119_0347/Class6-录音转写 (2).docx.md
LEC07/Class7_Notes.docx.md
LEC11/Case study-note.docx.md
[07]
LEC07/CLASS 7_Reading_List.docx.md
LEC07/Class 7 - Presentations.docx.md
LEC07/Class7_Notes.docx.md
LEC07/Ship Arrest.pptx.md
LEC07/同传转写导出_20261119_0355/Class7 同传 (1).docx.md
LEC07/同传转写导出_20261119_0355/Class7 同传 (2).docx.md
LEC07/同传转写导出_20261119_0355/Class7 同传 (3).docx.md
[08]
LEC08/Class 8 Amos Article.docx.md
LEC08/Class 8 Reading .docx.md
LEC08/Class 8_Slides as uploaded .pdf.md
LEC08/Class 8 Group3 Security for Costs Application.pptx.md
LEC08/Group 14 – CMAC v LMAA rules.pptx.md
LEC08/录音转写稿.docx.md
LEC06/Class 6 Group 11 - Emergency Arbitration by Sandra Quintaje  Gu Lifei.pptx.md
LEC07/Class 7 Slides Tribunal and Court Support.pdf.md
[09]
LEC09/Class 9 Reading.docx.md
LEC09/Class9_Reading_Notes（读书笔记精读）.docx.md
LEC09/Class9_Slides_Bilingual（PPT翻译）.pdf.md
LEC09/同传转写导出_20261119_0422/Class9-转写 (1).docx.md
LEC09/同传转写导出_20261119_0422/Class9-转写 (2).docx.md
作业/6328/Class9_Translation.docx.md
作业/6328/Class_9_Presentations_pink_amendments.docx.md
作业/6328/Group16_CSH_Enforcement_Process.pptx.md
作业/6328/Group16_CSH_Legal_Check.md.md
作业/6328/Group16_CSH_Slide_Notes.md.md
作业/6328/Group16_CSH_Slides_Review.pdf.md
作业/6328/其他组员的部分.pdf.md
作业/6328/初稿/初稿V1.docx.md
作业/6328/初稿/口述稿V2-带翻页.docx.md
作业/6328/初稿/口述稿V2.docx.md
作业/6328/初稿/我的部分ppt V1.pptx.md
作业/6328/初稿/我的部分ppt V2.pptx.md
[10]
LEC10/Class 10 Reading.docx.md
LEC10/Class 10 Mayer The_Dynamics_of_Conflict_A_Guide_to_Engagement_and..._----_(Chapter_10_Mediation).pdf.md
LEC10/Class 10 Reyes 2026 ADR Support_26_11_16_17_57_56.pdf.md
LEC10/11.18-Maritime-Arbitration-Presentation.pptx.md
LEC10/Class_10_Presentations_reviewed.docx.md
LEC10/Group 17_presentation.pptx.md
LEC10/同传转写导出_20261128_2102/6328-Lec10（下）.docx.md
LEC10/同传转写导出_20261128_2102/6328-lec10（上）.docx.md
[11,12]
LEC11/Class 11_Reading.docx.md
LEC11/Class 11 Presentations.docx.md
LEC11/Class_11_Slides_中文完整翻译.pdf.md
LEC11/Case study-note.docx.md
LEC11/Class_11_Team_Sian_notes.pdf.md
LEC11/Court of Appeal case how to read inconsistent incorporated contract clauses.pdf.md
LEC11/Task-费用计算.docx.md
LEC11/同传转写导出_20261128_2103/lec11-6328-1 (1).docx.md
LEC11/同传转写导出_20261128_2103/lec11-6328-1 (2).docx.md
[01,02,03,04,05,06,07,08,09]
笔记/LLAW6328_Class1-9_完整中英对照复习笔记.docx.md
[01,02,03,04,05,06,07,08]
作业/6328/Class1_Class8_课程材料.docx.md
[00,14]
考试/LLAW6328 Instructions for take-home exam.pdf.md
作业/LLAW6328 Instructions for take-home exam (1).pdf.md
'''
def mappings():
 topics=[];result=[]
 for line in MAPPING.strip().splitlines():
  if line.startswith('['):topics=line.strip('[]').split(',')
  else:result.extend((t,line) for t in topics)
 return result

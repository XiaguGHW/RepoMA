# 4.2 Classification Scheme and Codebook：改写草稿

依据 Jonas 对 v0.1 的批注 12、13、14、15、16、17、18、21、22（见 `Kommentare_Jonas_MA_v0.1.md`）。
修改原则：统一写成“Codebook 规定……”（规则），不写成“分类者做了……”（行为）；分清**单次分类**（只选一个类别）和**参考答案**（允许多个合法标签）。

Table 4.2 和 Figure 4.1 不变，只改正文和图 4.2 的图题。

---

## 改写后的英文正文

### 4.2 Classification Scheme and Codebook

A codebook was developed to support consistent classification (Appendix A). It defines the classes, the criteria for assigning an assembly to a class and the treatment of borderline cases. The codebook served three purposes: workshop participants were instructed to apply it, the prompts used in the LLM experiments are based on it, and the reference labels were established according to it (Section 4.4). It describes how a classification is to be carried out. How participants proceeded in detail cannot be observed, since only their labels and optional comments were recorded.

### 4.2.1 Classes

Following the concept of main function introduced in Section 2.1, the codebook requires each individual classification to assign an assembly to exactly one class according to its dominant main function, that is, the purpose for which the assembly exists in the process. Whether more than one class is consistent with the documentation of an assembly is assessed only when the reference labels are formed (Section 4.4). The classification scheme includes six classes for handling functions and one class for assemblies not covered by these six (Figure 4.1, Table 4.2). The handling classes are mainly distinguished by the number of rotary (R) and translational (T) actuators that realize the motion sequence. Further criteria are the gripping function, which identifies the Gripper, and the gantry test, which applies to assemblies with several translational axes and no rotary axis (Section 4.2.2).

*[Figure 4.1 und Table 4.2 unverändert]*

The Combined Unit class covers assemblies that perform a motion sequence specific to a handling task, combining translational and rotary movements or several translational movements, often with an integrated end effector, as in an assembly with a lifting axis, a swivel unit and a gripper. It differs from the Robot in that its kinematics are not exclusively rotary. Its boundary with the Multi-Axis System (Gantry) is defined by the gantry test: an assembly with only translational axes (R = 0, T ≥ 2) is a Multi-Axis System only if its axes are orthogonal, at least two of them are horizontal and the first horizontal axis is guided on both sides. If any of these conditions is not met, for example in an arrangement of one horizontal and one vertical axis, the assembly is a Combined Unit.

The class None of the Available Classes covers assemblies whose main function is not covered by the six handling classes. These include assemblies whose main function lies outside handling technology, such as joining, testing, measuring, protective enclosures or frames, as well as assemblies whose kinematics the handling classes do not capture. Machine frames, operator panels mounted on swivel arms and sensor units are typical examples from the dataset. Whether a particular assembly, such as a conveyor, counts as a handling unit is itself a matter of judgement, so this class also records the limits of the scheme. It is explicitly not intended as an alternative for difficult or ambiguous cases.

### 4.2.2 Decision Logic

The codebook prescribes a fixed sequence of steps for each classification (Figure 4.2).

First, the main function and the motion sequence of the assembly are identified. The designation and the CAD image are the starting point. Whenever they do not suffice to determine the main function, the actuators involved and, where relevant, the criteria of the gantry test, the codebook requires at least one further source from Teamcenter or DFC, such as the 3D view, the drawing or the bill of materials. Whether this is the case is left to the judgement of the person or model classifying the assembly.

Second, the actuators are counted according to the rules of the codebook. Only actuators that perform the main function and provide an independent direction of motion are counted. Actuators for auxiliary functions such as clamping or locking, actuators within end effectors such as those generating the gripping motion, and manual adjustment axes that are not moved during the process are excluded. Several actuators acting in the same direction count as one, as in the case of two parallel cylinders that produce a single stroke.

Third, the class is determined. If the main function is not covered by the handling classes, the assembly is assigned to None of the Available Classes. Otherwise, the class follows from a decision table with R in the rows and T in the columns. Two cases require an additional check. An assembly without counted actuators (R = 0, T = 0) is assigned to Gripper if it has a gripping function and to None of the Available Classes otherwise. An assembly with only translational axes (R = 0, T ≥ 2) is assigned to Multi-Axis System (Gantry) if it passes the gantry test described in Section 4.2.1 and to Combined Unit otherwise.

*Figure 4.2: Codebook classification decision flowchart*

Finally, the result is checked against the class definitions and eight documented borderline cases. A gripper mounted on a lifting cylinder, for example, is assigned to Linear Unit because the gripper is treated as an end effector and the lifting axis is the only axis counted. An articulated robot on an additional linear axis, in contrast, is classified as Combined Unit, since its kinematics are no longer exclusively rotary. Appendix A contains the full codebook and all borderline cases.

These rules lead each individual classification to a single class. They do not, however, rule out that the documentation of an assembly is consistent with more than one class, for instance when the decisive component is described differently in the drawing and in the bill of materials. Such cases were identified when the reference labels were formed and are recorded as ambiguous assemblies with several allowed labels (Section 4.4).

---

## 改了什么（对应批注）

| 批注 | 原文问题 | 改法 |
|---|---|---|
| 17（4.2 开头） | „Workshop participants and the LLM follow the same classification rules“：我们无法知道参与者是否真的遵循了规则 | 改成 Codebook 的三种用途（参与者被要求使用、Prompt 以它为基础、参考答案按它建立），并加一句：参与者的具体做法观察不到，只记录了标签和备注 |
| 12 | „each assembly is assigned to exactly one class“：没说明是哪个环节 | 写成 Codebook 要求**每次分类**只选一个类别；是否有多个类别都合理，在建立参考答案时判断（指向 4.4） |
| 13 | „distinguished by the number of R and T“ | 改成 „mainly distinguished“，并列出其他标准：夹取功能、Gantry 测试 |
| 14 | KE 和 MA 只做了定性区分，没说 Gantry 测试是什么 | 在 4.2.1 写明 Gantry 测试的三个条件和“一水平一竖直 → KE”的例子；4.2.2 第三步直接引用 |
| 18 | „If the main function is not a handling function“：类别定义不一定涵盖所有搬运功能 | 改成 „not covered by the handling classes“；NC 段落加一句：某物算不算搬运单元（如传送带）本身是判断问题 |
| 15 | „Classification follows a fixed sequence“：谁的分类？ | 改成 „The codebook prescribes a fixed sequence of steps for each classification“ |
| 16 | „Unless the image clearly shows the motion sequence“：谁判断“清楚”？而且不只是运动过程 | 写明需要从资料中看出的不只是运动过程，还有执行器和 Gantry 条件；判断由分类的人或模型自己做出 |
| 17（第二步） | „the actuators are counted“ 读起来像描述参与者的行为 | 改成 „counted according to the rules of the codebook“，整段都是规则描述 |
| 21 | 图题 | 改成 „Codebook classification decision flowchart“ |
| 22 | 边界情况那段暗示每个组件只有一个类别，和多义参考答案矛盾 | 结尾加一段：规则让每次分类得到一个类别，但资料可能和多个类别都相符，这类情况在建立参考答案时记为多义（指向 4.4） |

另外：
- 手动调节轴补了“过程中不运动”的限定，和 Codebook 第 3 节一致。
- Gantry 测试从第三步挪到 4.2.1 的 KE/MA 区分里，第三步只引用它，避免重复。
- 第 19 条（„A“ → „R“）需要你在 Word 里确认具体位置。这版里“R = 0, T = 0”的写法是统一的，如果原来的笔误就在这段，改写后应该已经消失。

## 需要你核对的
- **第一句关于 Prompt 的说法：** “the prompts used in the LLM experiments are based on it”，要确认所有 Prompt（P1–P4）都基于 Codebook。如果 P1 只给了类别名称、没给 Codebook，要改成 “the prompts P2–P4” 之类。
- **“optional comments”：** 确认 Workshop 表里参与者确实可以写备注（Jonas 说过“nur das Label inkl. Zusatzinformationen”）。
- **Section 4.4：** 引用的是讲参考答案和 E1/E2/M 的那一节。如果你调整第 4 章结构，编号要跟着改。

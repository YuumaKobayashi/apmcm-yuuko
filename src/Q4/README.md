# 噪声情景与通信范围

| 题目问法           | 作答                                                                     | 对应文件                                                     |
| -------------- | ---------------------------------------------------------------------- | -------------------------------------------------------- |
| 如何把声学与行为合成效能？  | 按保真度、阈值和噪声损失确定识别保留比例，混合自然声与对照声的八类概率，再计算抬头、鸣叫和靠近的加权期望。联系情景加重鸣叫，招募情景加重靠近 | [scenarios.py](scenarios.py)                             |
| 典型群体的半径和敏感性？   | 取 8 只，按情境、行为权重和效用门槛筛选；最远合格距离即半径                                        | [joint_radius.csv](joint_radius.csv)                     |
| 一次有几只响应？       | 以群体反应概率乘以有反应时的平均响应只数，表中对 1、2、4、8 只四种假设作比较                              | [individual_sensitivity.csv](individual_sensitivity.csv) |
| 噪声使反应概率改变多少？   | 以 8 只通勤、双声型、100 m、宽度 0.05 为例，20% 保真度损失使预测反应概率从 57.4% 降至 44.0%          | [joint_response.csv](joint_response.csv)                 |
| 怎样改进试验并提出保护建议？ | 在企鹅位置同步测空气声级、海况及个体反应，设置匹配对照评估安静时段或改航。具体限速或缓冲距离需现场标定                    | [paper.tex](../论文格式/英文稿/paper.tex)                       |

以 8 只通勤企鹅为例，在三种行为等权、识别阈值为 0.5 的条件下，假设声学保真度下降 20%，平直型、调制型和双声型的通信半径分别从 84、144 和 169 m 缩至 54、100 和 134 m。这里的 20% 是情景设定，现场声级与保真度的关系还需实测。

图 B5 用 4 m 归一化曲线展示声学阈值半径对噪声假设的敏感性。主结果还考虑群体行为概率和效用门槛。圆形覆盖面积是几何估算，响应只数则取决于群体中实际参与的比例。

后续试验可同时记录企鹅位置的空气声级、海况和逐只反应，再用相似海域作对照，评估安静时段或改航是否能减轻干扰。

[情景表](scenarios.csv) · [联合区间](joint_radius.csv) · [响应只数敏感性](individual_sensitivity.csv) · [图 B5](figures/fig_B5_q4_noise_range_compression.png)

## English · Noise scenarios and communication range

| Question                                      | Answer                                                                                                                                                                                                               | Document                                                 |
| --------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------- |
| How are acoustics and behavior combined?      | Fidelity, threshold and loss determine retention. Mix call and control combination probabilities, then weight head-raising, vocalizing and approach. Contact emphasizes vocalizing; recruitment emphasizes approach. | [scenarios.py](scenarios.py)                             |
| What determines effective radius?             | For eight birds, select context, behavioral weights and utility cutoff. Radius is the farthest eligible distance.                                                                                                    | [joint_radius.csv](joint_radius.csv)                     |
| How many birds respond per exposure?          | Multiply group response probability by an assumed mean of 1, 2, 4 or 8 birds conditional on responding.                                                                                                              | [individual_sensitivity.csv](individual_sensitivity.csv) |
| How does noise affect response probability?   | At 100 m for eight commuting birds and two-voice calls, a 20% fidelity loss reduces modelled response probability from 57.4% to 44.0% at width 0.05.                                                                 | [joint_response.csv](joint_response.csv)                 |
| What should field trials and management test? | Measure airborne exposure, sea state and individual responses together. Test quiet periods or routing changes against matched sites; local calibration is needed for operational limits.                             | [paper.tex](../论文格式/英文稿/paper.tex)                       |

For a commuting group of eight penguins, with equal weights for the three behaviors and a recognition threshold of 0.5, a hypothetical 20% loss of acoustic fidelity reduces estimated communication radii from 84, 144, and 169 m to 54, 100, and 134 m for flat, modulated, and two-voice calls, respectively. Field measurements are needed to relate received sound levels to the assumed fidelity loss.

Figure B5 shows how the acoustic threshold radius changes under different noise assumptions, using a 4 m baseline. The main estimates also use group response probabilities and a minimum behavioral utility. The circular coverage area is a geometric estimate, and estimates of the number of responding birds depend on how many birds in the group actually participate.

Future trials could record airborne sound levels at the penguins’ location, sea conditions, and individual responses. Comparing similar areas would help test whether quiet periods or changes to vessel routes reduce disturbance.

[Scenario results](scenarios.csv) · [Joint uncertainty intervals](joint_radius.csv) · [Sensitivity to the number of responders](individual_sensitivity.csv) · [Figure B5](figures/fig_B5_q4_noise_range_compression.png)

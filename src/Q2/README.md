# 叫声传播距离

| 题目问法              | 作答                                                                                | 对应文件                                                        |
| ----------------- | --------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| 保真度如何定义和拟合？       | 三种相关系数等权平均，按有效数加权单调拟合，在对数距离上插值                                                    | [propagation.py](propagation.py)                            |
| 两档距离、区间和敏感性是什么？   | 0.5、0.6、0.7 对应可能、能够、可靠识别。等权 0.5 时双声型最远；0.7 时调制型和双声型区间重叠。查 equal 行看主结果，其余权重用于敏感性分析 | [q2_ranges.csv](q2_ranges.csv)                              |
| 回放结果支持把阈值当作听辨界限吗？ | 按类型和实测距离匹配预测保真度，低于 0.5 的自然声回放仍有 18/25 次观察到反应。阈值用于情景比较，听辨界限尚待实验标定                  | [playback_by_fidelity.csv](tables/playback_by_fidelity.csv) |

主分析把声谱图、幅度谱和振幅包络的相关系数等权平均，三项均以 1 m 录音为参照。识别阈值为 0.5 时，平直型、调制型和双声型的距离分别为 84、144 和 169 m。阈值升到 0.7 后，三者分别为 35、77 和 79 m，后两者的区间重叠。

图 B4 上半部分是原始相关系数，下半部分以 4 m 为基准，用于比较相对衰减。原数据没有逐行录音编号，重抽样区间依赖对重复录音排列的假设。

[主曲线](q2_fidelity.png) · [图 B4](figures/fig_B4_data03_11_raw_vs_normalized_degradation.png) · [距离与区间](q2_ranges.csv) · [录音重抽样](crossed_recordings.csv)

## English · Call propagation range

| Question                                        | Answer                                                                                                                                                                                                                    | Document                                                    |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------- |
| How is fidelity fitted?                         | Average the three correlations equally, fit a decreasing curve weighted by valid counts, and interpolate on log distance.                                                                                                 | [propagation.py](propagation.py)                            |
| What are the ranges and uncertainties?          | Thresholds 0.5, 0.6 and 0.7 denote possible, intermediate and reliable recognition. Two-voice calls lead at 0.5; modulated and two-voice intervals overlap at 0.7. Filter weights=equal for primary ranges and intervals. | [q2_ranges.csv](q2_ranges.csv)                              |
| Do playback trials validate a detection cutoff? | Matching playback type and distance to predicted fidelity gives 18 responses in 25 natural-call exposures below 0.5. The thresholds remain scenario assumptions.                                                          | [playback_by_fidelity.csv](tables/playback_by_fidelity.csv) |

The main analysis gives equal weight to spectrogram, amplitude spectrum, and amplitude envelope correlations. All three use recordings at 1 m as the reference. At a recognition threshold of 0.5, the estimated ranges are 84 m for flat calls, 144 m for modulated calls, and 169 m for two-voice calls. At 0.7, the estimates fall to 35, 77, and 79 m, with overlapping intervals for the last two types.

Figure B4 shows raw correlations in the upper panels and relative decay from the 4 m baseline in the lower panels. The raw data have no recording ID for each row, so the resampling intervals depend on assumptions about how repeated recordings are arranged.

[Main curves](q2_fidelity.png) · [Figure B4](figures/fig_B4_data03_11_raw_vs_normalized_degradation.png) · [Ranges and intervals](q2_ranges.csv) · [Recording resampling](crossed_recordings.csv)

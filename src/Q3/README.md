# 回放反应与潜伏期

| 题目问法              | 作答                                                                                                                 | 对应文件                                                                                  |
| ----------------- | ------------------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------------------- |
| 自然声和对照声差多少？       | 总体反应率分别为 90/139 和 18/139，相差 51.8 个百分点                                                                              | [data02_overall_response_summary.csv](tables/data02_overall_response_summary.csv)     |
| 哪些行为一起出现？         | 对照组仅见无反应、单独抬头或单独鸣叫，自然声组八种组合均出现                                                                                     | [data02_behavior_combinations_8way.csv](tables/data02_behavior_combinations_8way.csv) |
| 叫声、情境、距离如何改变组合概率？ | 例如 8 只通勤、100 m 时，仅抬头加鸣叫的预测概率依次为平直 23.8%、调制 14.2%、双声 10.7%、对照 1.4%。按 Context 和 Distance 可比较其他条件                     | [q3_predictions.csv](q3_predictions.csv)                                              |
| 企鹅数的影响有多大？        | 固定双声型、通勤、100 m，4、8、16 只时的模型反应概率为 66.1%、57.4%、48.6%                                                                 | [group_size_contrast.csv](group_size_contrast.csv)                                    |
| 反应强度如何比较？         | 自然声与对照声的平均抬头时长为 10.34 和 1.37 s；表内另列靠近时长、回放前后鸣叫数                                                                    | [q3_intensity.csv](q3_intensity.csv)                                                  |
| 指定距离多久开始反应？       | 在 N=8 的 50、100、150 m 行读取 conditional_time_s 和区间，同时看 observation。调制型、通勤、100 m 的实测应标“无反应”（0/1）；模型给出的 1.76 s 是有反应时的估计 | [q3_predictions.csv](q3_predictions.csv)                                              |

139 对回放中，自然声有 90 次引发反应，对照声有 18 次。图 B3 把抬头、鸣叫和靠近归为八种组合，两面板的比例都以相应组别的全部回放次数为分母。

回放开始后观察 60 秒。计算首次反应时间时，只取已标记为有反应的行为，保留实测 0 秒；没有反应的记录只用于估计反应概率。100 m 的调制型回放实测为 0/5，其中符合“通勤、8 只”条件的是 0/1。预测表另列每个情景的反应概率和有反应时的潜伏期。

[实验方法](https://doi.org/10.12688/openreseurope.24618.1) · [图 B3](figures/fig_B3_data02_behavior_combinations.png) · [回放频数](tables/observed_distance_counts.csv) · [异常记录](tables/data02_anomalies_raw.csv) · [预测表](q3_predictions.csv)

## English · Playback responses and latency

| Question                                              | Answer                                                                                                                                                                                                               | Document                                                                              |
| ----------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------- |
| How do natural and control sounds compare?            | Response rates are 90/139 and 18/139, a difference of 51.8 percentage points.                                                                                                                                        | [data02_overall_response_summary.csv](tables/data02_overall_response_summary.csv)     |
| Which behaviors occur together?                       | Controls yielded no response, head-raising alone or vocalizing alone. All eight combinations occurred with natural calls.                                                                                            | [data02_behavior_combinations_8way.csv](tables/data02_behavior_combinations_8way.csv) |
| How do type, context and distance relate to outcomes? | At 100 m for eight commuting birds, predicted head-raising plus vocalizing without approach is 23.8%, 14.2%, 10.7% and 1.4% for flat, modulated, two-voice and control sounds. Compare rows by context and distance. | [q3_predictions.csv](q3_predictions.csv)                                              |
| How does group size matter?                           | For two-voice calls at 100 m during commuting, modelled response probabilities are 66.1%, 57.4% and 48.6% for groups of 4, 8 and 16.                                                                                 | [group_size_contrast.csv](group_size_contrast.csv)                                    |
| How strong are the responses?                         | Mean head-up duration is 10.34 versus 1.37 s. The table also gives approach duration and pre- and post-playback call counts.                                                                                         | [q3_intensity.csv](q3_intensity.csv)                                                  |
| How long until the first response?                    | Read conditional_time_s and its interval at 50, 100 and 150 m for N=8 alongside observation. The matching modulated trial at 100 m during commuting had no observed response; 1.76 s is conditional on responding.   | [q3_predictions.csv](q3_predictions.csv)                                              |

Across 139 paired trials, natural calls elicited 90 responses and control sounds elicited 18. Figure B3 groups head-raising, vocalizing, and approaching into eight combinations. In both panels, percentages use all playbacks in the relevant group as the denominator.

Observations covered the first 60 seconds after playback began. First-response latency uses only behaviors marked as present. Measured latencies of 0 seconds are retained, and trials with no response contribute only to the response probability estimate. At 100 m, none of five modulated-call trials elicited a response. One of those trials matched the commuting group of eight. The predictions table gives the probability of a response and the estimated latency when a response occurs.

[Experimental methods](https://doi.org/10.12688/openreseurope.24618.1) · [Figure B3](figures/fig_B3_data02_behavior_combinations.png) · [Observed counts](tables/observed_distance_counts.csv) · [Anomaly records](tables/data02_anomalies_raw.csv) · [Predictions](q3_predictions.csv)

# Board JSON · v2

以 [12 秒样例](../examples/pulse/board.json) 为可复制模板。UTF-8，整数毫秒，时间区间左闭右开。每个对象可保留额外的创作字段。

| 顶层字段 | 约定 |
|---|---|
| title, ratio | 非空片名与画幅，如 9:16 |
| duration_ms | 正整数，成片总长 |
| coverage | full 要求每镜有 image、video 两条非空提示词。board 允许只做分镜或节选，另在说明中列明范围 |
| assets | 对象，键为稳定 ID，值为非空设定文本。允许空对象 |
| shots | 按播放顺序排列的非空镜头数组 |
| loop | 可选布尔值，循环时最后一镜也要声明转入首镜 |
| state | 可选续作对象，建议记录 revision、locked、changed、review、next。每次另存版本 |

| 每镜字段 | 约定 |
|---|---|
| id | 唯一稳定字符串，用英文字母开头，后接字母、数字、下划线或短横线。顺序由数组决定 |
| start_ms, end_ms | 成片绝对时间。首镜从 0 开始，相邻镜边界一致，末镜结束于总长 |
| assets | 不重复的资产 ID 数组。无资产填 [] |
| purpose, camera, first, last, sound | 分别写意图、机位或构图、首帧、末帧、声音与时间点。无声明确填静默 |
| beats | 非空数组。每项为 [镜内结束毫秒, 动作文字]，从局部零点依次连续排列，最后一项等于镜长 |
| transition | 出镜交接对象。to 是下一镜 ID，anchor 是共同参照或有意破坏的规则，cut 描述切点和动机。非循环尾镜省略或填 null |
| image, video | 可以直接复制的提示词，按 coverage 核验。双帧可在 image 中分别注明 |

校验器只验证结构、引用、边界和覆盖。摄影逻辑、语义一致性、口播速度、state 中的决定及画面可读性由导演复核。预演可在浏览器选择与 ID 同名的本地图片，如 S01.png 和 S01-end.png。

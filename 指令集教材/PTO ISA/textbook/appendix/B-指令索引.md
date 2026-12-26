# 附录 B 指令索引（LIB 顶层 141 个中文页）

> 本文件由 `tools/gen_appendix_b.py` 自动生成，请勿手工编辑。
> 重新生成：在 `textbook/` 下运行 `python tools/gen_appendix_b.py`。

## B.1 计数口径

本地材料里有四个容易混淆的数字，本附录统一说明如下：

| 数字 | 含义 | 来源 |
|---:|---|---|
| 141 | `docs/isa/` 顶层 `*_zh.md` 页面总数（不含 `comm/` 子目录） | `pto-isa-v9.2.2/docs/isa/` |
| 139 | 其中指令页数量（= 141 − 2 个参考页） | 同上；参考页为 `README_zh.md`、`conventions_zh.md` |
| 138 | `manifest.yaml` 登记的指令条数 | `pto-isa-v9.2.2/docs/isa/manifest.yaml` |
| 134 | 头文件中的唯一指令 API 数量 | 手册 `appendix-d-instruction-family-matrix_zh.md` §D.3 |

**差异说明**：`139` 与 `138` 的差值为 1，来自以下页面——它们有 `*_zh.md` 文件，但不在 `manifest.yaml` 与手册附录 D 中：

- `TPARTSEL`：`页面存在但不在 manifest.yaml / 手册附录 D 中；按其简介（掩码 Tile 在两个源 Tile 间逐元素选择，接口复用 TSEL）归入逐元素族`

本附录按页面文件集合收录，因此包含它们；引用“指令条数”时请注明口径。

“示例”表示页面含 `## 示例` 小节；“实现检查”表示页面正文出现“实现检查”字样。
**这两个标记不代表硬件支持矩阵**，具体代际约束以页面正文为准。

## B.2 族统计

| 族 | 页面数 |
|---|---:|
| 同步 | 1 |
| 手动 / 资源绑定 | 6 |
| 逐元素（Tile-Tile） | 30 |
| Tile-标量 / Tile-立即数 | 19 |
| 轴归约 / 扩展 | 28 |
| 内存（GM <-> Tile） | 7 |
| 矩阵乘 | 9 |
| 数据搬运 / 布局 | 15 |
| 复杂指令 | 20 |
| 核间通信 | 4 |
| 参考页（README / conventions） | 2 |
| **合计** | **141** |

## B.3 分族索引

### 同步（1）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| SYNCALL | `SYNCALL_zh.md` | 是 | — |

### 手动 / 资源绑定（6）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| SETFMATRIX | `SETFMATRIX_zh.md` | 是 | — |
| SET_IMG2COL_PADDING | `SET_IMG2COL_PADDING_zh.md` | 是 | — |
| SET_IMG2COL_RPT | `SET_IMG2COL_RPT_zh.md` | 是 | — |
| SET_QUANT_SCALAR | `SET_QUANT_SCALAR_zh.md` | 是 | — |
| SET_QUANT_VECTOR | `SET_QUANT_VECTOR_zh.md` | 是 | — |
| TASSIGN | `TASSIGN_zh.md` | 是 | 是 |

### 逐元素（Tile-Tile）（30）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TABS | `TABS_zh.md` | 是 | 是 |
| TADD | `TADD_zh.md` | 是 | 是 |
| TAND | `TAND_zh.md` | 是 | 是 |
| TCMP | `TCMP_zh.md` | 是 | 是 |
| TCVT | `TCVT_zh.md` | 是 | — |
| TDIV | `TDIV_zh.md` | 是 | 是 |
| TEXP | `TEXP_zh.md` | 是 | 是 |
| TFMOD | `TFMOD_zh.md` | 是 | — |
| TLOG | `TLOG_zh.md` | 是 | 是 |
| TMADD | `TMADD_zh.md` | 是 | 是 |
| TMAX | `TMAX_zh.md` | 是 | 是 |
| TMIN | `TMIN_zh.md` | 是 | 是 |
| TMUL | `TMUL_zh.md` | 是 | 是 |
| TMULA | `TMULA_zh.md` | 是 | 是 |
| TNEG | `TNEG_zh.md` | 是 | 是 |
| TNOT | `TNOT_zh.md` | 是 | 是 |
| TOR | `TOR_zh.md` | 是 | 是 |
| TPARTSEL | `TPARTSEL_zh.md` | 是 | 是 |
| TPOW | `TPOW_zh.md` | 是 | 是 |
| TPRELU | `TPRELU_zh.md` | 是 | 是 |
| TRECIP | `TRECIP_zh.md` | 是 | 是 |
| TRELU | `TRELU_zh.md` | 是 | 是 |
| TREM | `TREM_zh.md` | 是 | 是 |
| TRSQRT | `TRSQRT_zh.md` | 是 | 是 |
| TSEL | `TSEL_zh.md` | 是 | 是 |
| TSHL | `TSHL_zh.md` | 是 | 是 |
| TSHR | `TSHR_zh.md` | 是 | 是 |
| TSQRT | `TSQRT_zh.md` | 是 | 是 |
| TSUB | `TSUB_zh.md` | 是 | 是 |
| TXOR | `TXOR_zh.md` | 是 | 是 |

### Tile-标量 / Tile-立即数（19）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TADDS | `TADDS_zh.md` | 是 | 是 |
| TANDS | `TANDS_zh.md` | 是 | 是 |
| TAXPY | `TAXPY_zh.md` | 是 | — |
| TCMPS | `TCMPS_zh.md` | 是 | 是 |
| TDIVS | `TDIVS_zh.md` | 是 | 是 |
| TEXPANDS | `TEXPANDS_zh.md` | 是 | 是 |
| TFMODS | `TFMODS_zh.md` | 是 | 是 |
| TLRELU | `TLRELU_zh.md` | 是 | 是 |
| TMAXS | `TMAXS_zh.md` | 是 | 是 |
| TMINS | `TMINS_zh.md` | 是 | 是 |
| TMULS | `TMULS_zh.md` | 是 | 是 |
| TORS | `TORS_zh.md` | 是 | 是 |
| TPOWS | `TPOWS_zh.md` | 是 | 是 |
| TREMS | `TREMS_zh.md` | 是 | 是 |
| TSELS | `TSELS_zh.md` | 是 | 是 |
| TSHLS | `TSHLS_zh.md` | 是 | 是 |
| TSHRS | `TSHRS_zh.md` | 是 | 是 |
| TSUBS | `TSUBS_zh.md` | 是 | 是 |
| TXORS | `TXORS_zh.md` | 是 | 是 |

### 轴归约 / 扩展（28）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TCOLARGMAX | `TCOLARGMAX_zh.md` | 是 | 是 |
| TCOLARGMIN | `TCOLARGMIN_zh.md` | 是 | 是 |
| TCOLEXPAND | `TCOLEXPAND_zh.md` | 是 | 是 |
| TCOLEXPANDADD | `TCOLEXPANDADD_zh.md` | 是 | — |
| TCOLEXPANDDIV | `TCOLEXPANDDIV_zh.md` | 是 | — |
| TCOLEXPANDEXPDIF | `TCOLEXPANDEXPDIF_zh.md` | 是 | — |
| TCOLEXPANDMAX | `TCOLEXPANDMAX_zh.md` | 是 | — |
| TCOLEXPANDMIN | `TCOLEXPANDMIN_zh.md` | 是 | — |
| TCOLEXPANDMUL | `TCOLEXPANDMUL_zh.md` | 是 | — |
| TCOLEXPANDSUB | `TCOLEXPANDSUB_zh.md` | 是 | — |
| TCOLMAX | `TCOLMAX_zh.md` | 是 | 是 |
| TCOLMIN | `TCOLMIN_zh.md` | 是 | 是 |
| TCOLPROD | `TCOLPROD_zh.md` | 是 | 是 |
| TCOLSUM | `TCOLSUM_zh.md` | 是 | 是 |
| TROWARGMAX | `TROWARGMAX_zh.md` | 是 | 是 |
| TROWARGMIN | `TROWARGMIN_zh.md` | 是 | 是 |
| TROWEXPAND | `TROWEXPAND_zh.md` | 是 | 是 |
| TROWEXPANDADD | `TROWEXPANDADD_zh.md` | 是 | — |
| TROWEXPANDDIV | `TROWEXPANDDIV_zh.md` | 是 | — |
| TROWEXPANDEXPDIF | `TROWEXPANDEXPDIF_zh.md` | 是 | — |
| TROWEXPANDMAX | `TROWEXPANDMAX_zh.md` | 是 | — |
| TROWEXPANDMIN | `TROWEXPANDMIN_zh.md` | 是 | — |
| TROWEXPANDMUL | `TROWEXPANDMUL_zh.md` | 是 | — |
| TROWEXPANDSUB | `TROWEXPANDSUB_zh.md` | 是 | — |
| TROWMAX | `TROWMAX_zh.md` | 是 | 是 |
| TROWMIN | `TROWMIN_zh.md` | 是 | 是 |
| TROWPROD | `TROWPROD_zh.md` | 是 | 是 |
| TROWSUM | `TROWSUM_zh.md` | 是 | 是 |

### 内存（GM <-> Tile）（7）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| MGATHER | `MGATHER_zh.md` | 是 | — |
| MSCATTER | `MSCATTER_zh.md` | 是 | — |
| TLOAD | `TLOAD_zh.md` | 是 | 是 |
| TPREFETCH | `TPREFETCH_zh.md` | 是 | — |
| TPREFETCH_ASYNC | `TPREFETCH_ASYNC_zh.md` | 是 | — |
| TSTORE | `TSTORE_zh.md` | 是 | 是 |
| TSTORE_FP | `TSTORE_FP_zh.md` | 是 | 是 |

### 矩阵乘（9）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TGEMV | `TGEMV_zh.md` | 是 | 是 |
| TGEMV_ACC | `TGEMV_ACC_zh.md` | 是 | 是 |
| TGEMV_BIAS | `TGEMV_BIAS_zh.md` | 是 | 是 |
| TGEMV_MX | `TGEMV_MX_zh.md` | 是 | — |
| TMATMUL | `TMATMUL_zh.md` | 是 | 是 |
| TMATMUL_ACC | `TMATMUL_ACC_zh.md` | 是 | — |
| TMATMUL_BIAS | `TMATMUL_BIAS_zh.md` | 是 | — |
| TMATMUL_MX | `TMATMUL_MX_zh.md` | 是 | 是 |
| TMATMUL_MX_HIF4 | `TMATMUL_MX_HIF4_zh.md` | — | — |

### 数据搬运 / 布局（15）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TCONCAT | `TCONCAT_zh.md` | 是 | 是 |
| TDEINTERLEAVE | `TDEINTERLEAVE_zh.md` | 是 | 是 |
| TEXTRACT | `TEXTRACT_zh.md` | 是 | 是 |
| TEXTRACT_FP | `TEXTRACT_FP_zh.md` | 是 | 是 |
| TFILLPAD | `TFILLPAD_zh.md` | 是 | — |
| TFILLPAD_EXPAND | `TFILLPAD_EXPAND_zh.md` | 是 | — |
| TFILLPAD_INPLACE | `TFILLPAD_INPLACE_zh.md` | 是 | — |
| TIMG2COL | `TIMG2COL_zh.md` | 是 | 是 |
| TINSERT | `TINSERT_zh.md` | 是 | 是 |
| TINSERT_FP | `TINSERT_FP_zh.md` | 是 | 是 |
| TINTERLEAVE | `TINTERLEAVE_zh.md` | 是 | 是 |
| TMOV | `TMOV_zh.md` | 是 | 是 |
| TMOV_FP | `TMOV_FP_zh.md` | 是 | 是 |
| TRESHAPE | `TRESHAPE_zh.md` | 是 | — |
| TTRANS | `TTRANS_zh.md` | 是 | 是 |

### 复杂指令（20）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TCI | `TCI_zh.md` | 是 | 是 |
| TDEQUANT | `TDEQUANT_zh.md` | 是 | — |
| TGATHER | `TGATHER_zh.md` | 是 | 是 |
| TGATHERB | `TGATHERB_zh.md` | 是 | 是 |
| THISTOGRAM | `THISTOGRAM_zh.md` | 是 | — |
| TMRGSORT | `TMRGSORT_zh.md` | 是 | — |
| TPARTADD | `TPARTADD_zh.md` | 是 | 是 |
| TPARTARGMAX | `TPARTARGMAX_zh.md` | 是 | 是 |
| TPARTARGMIN | `TPARTARGMIN_zh.md` | 是 | 是 |
| TPARTMAX | `TPARTMAX_zh.md` | 是 | 是 |
| TPARTMIN | `TPARTMIN_zh.md` | 是 | 是 |
| TPARTMUL | `TPARTMUL_zh.md` | 是 | 是 |
| TPRINT | `TPRINT_zh.md` | 是 | — |
| TQUANT | `TQUANT_zh.md` | 是 | — |
| TQUANT_DN | `TQUANT_DN_zh.md` | 是 | — |
| TQUANT_HIF4 | `TQUANT_HIF4_zh.md` | — | — |
| TRANDOM | `TRANDOM_zh.md` | 是 | 是 |
| TSCATTER | `TSCATTER_zh.md` | 是 | 是 |
| TSORT32 | `TSORT32_zh.md` | 是 | — |
| TTRI | `TTRI_zh.md` | 是 | 是 |

### 核间通信（4）

| 指令 | 页面 | 示例 | 实现检查 |
|---|---|:---:|:---:|
| TALLOC | `TALLOC_zh.md` | 是 | — |
| TFREE | `TFREE_zh.md` | 是 | — |
| TPOP | `TPOP_zh.md` | 是 | — |
| TPUSH | `TPUSH_zh.md` | 是 | — |

### 参考页（2）

| 页面 | 说明 |
|---|---|
| `README_zh.md` | LIB 指令参考的目录与族分类（10 类）；附录 B 的族分类以它为准 |
| `conventions_zh.md` | 物理形状 / 有效形状 / 步长 / 对齐 / 事件与同步等通用约定 |

## B.4 IR 页面地图（COMMUNITY 17 个页面）

本表由脚本扫描 `cann-920-pto-isa/docs/ir/` 生成，列出每个 IR 页面的主题与代表操作。
**这是“页面地图”，不是完整指令清单**：每个页面的操作数量、变体和代际约束，以页面正文为准。

| IR 页面 | 主题 | 代表操作 |
|---|---|---|
| `broadcast_ops.md` | 广播运算 | `pto.tcolexpand`、`pto.trowexpand`、`pto.trowexpandsub`、`pto.trowexpandmul`、`pto.trowexpanddiv`、`pto.tcolexpandmax` 等 16 个 |
| `complex_cast_ops.md` | 数据类型转换 | `pto.tcvt`、`pto.tquant`、`pto.tdequant` |
| `complex_init_ops.md` | 初始化 | `pto.tci`、`pto.trandom`、`pto.ttri`、`pto.tfillpad` |
| `complex_layout_ops.md` | 布局变换 | `pto.treshape`、`pto.tconcat`、`pto.tconcatidx`、`pto.textract`、`pto.tinsert`、`pto.tgather` 等 8 个 |
| `complex_sort_ops.md` | 排序 | `pto.tsort32`、`pto.tmrgsort`、`pto.thistogram` |
| `complex_union_ops.md` | Union 计算 | `pto.tpartadd`、`pto.tpartmul`、`pto.tpartmax`、`pto.tpartmin`、`pto.tpartargmax`、`pto.tpartargmin` |
| `cv_pipe_ops.md` | 核内 CV Pipe 通信操作 | `pto.aic_initialize_pipe`、`pto.aiv_initialize_pipe`、`pto.tpush_to_aiv`、`pto.tpush_to_aic`、`pto.tpop_from_aic`、`pto.tpop_from_aiv` 等 16 个 |
| `data_movement_ops.md` | 数据搬运操作 | `pto.tload`、`pto.tprefetch`、`pto.tprefetch_async`、`pto.tstore`、`pto.mgather`、`pto.mscatter` 等 10 个 |
| `elementwise_binary_ops.md` | 逐元素双目运算 | `pto.tadd`、`pto.tand`、`pto.tor`、`pto.tsub`、`pto.tmul`、`pto.tmin` 等 15 个 |
| `elementwise_transcendental_ops.md` | 逐元素算术与超越函数 | `pto.tdiv`、`pto.tlog`、`pto.trecip`、`pto.trsqrt`、`pto.tsqrt`、`pto.texp` 等 8 个 |
| `elementwise_unary_ops.md` | 逐元素单目运算 | `pto.tabs`、`pto.tnot`、`pto.trelu`、`pto.tneg` |
| `matrix_compute_ops.md` | 矩阵计算操作 | `pto.tmatmul`、`pto.tmatmul.acc`、`pto.tmatmul.bias`、`pto.tmatmul.mx`、`pto.tmatmul.mx.acc`、`pto.tmatmul.mx.bias` 等 12 个 |
| `pointer_and_view_ops.md` | 指针与视图操作 | `pto.addptr`、`pto.castptr`、`pto.make_tensor_view`、`pto.get_tensor_view_dim`、`pto.partition_view`、`pto.subview` 等 12 个 |
| `reduction_ops.md` | 归约运算 | `pto.trowsum`、`pto.trowprod`、`pto.trowmax`、`pto.trowmin`、`pto.trowargmax`、`pto.trowargmin` 等 12 个 |
| `resource_binding_ops.md` | 资源绑定操作 | `pto.alloc_tile` |
| `runtime_and_debug_ops.md` | 运行时与调试操作 | `pto.get_block_idx`、`pto.get_subblock_idx`、`pto.get_block_num`、`pto.get_subblock_num`、`pto.tsetval`、`pto.tgetval` 等 9 个 |
| `tile_scalar_immediate_ops.md` | Tile-标量 / Tile-立即数操作 | `pto.tadds`、`pto.taddsc`、`pto.tands`、`pto.tcmps`、`pto.tdivs`、`pto.texpands` 等 20 个 |

## B.5 `comm/` 子目录（13 个中文页）

**重要**：`docs/isa/comm/` 下的页面**不在 §B.1–§B.3 的 141 个顶层页之内**（那三节按约定不含 `comm/` 子目录）。NPU 间通信指令全部位于这里，所以在 §B.2/B.3 的族表里找不到 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE`。

| 页面 | 说明 |
|---|---|
| `comm/README_zh.md` | `comm/` 子目录的说明页 |
| `comm/TBROADCAST_zh.md` | 集合通信：把根节点数据广播到并行组所有 rank |
| `comm/TGATHER_zh.md` | 通信侧 gather |
| `comm/TGET_zh.md` | 远程读：把远端 NPU 数据读到本地内存（经 UB staging） |
| `comm/TGET_ASYNC_zh.md` | 异步远程读：立即返回 `AsyncEvent`，用 `AsyncSession` |
| `comm/TNOTIFY_zh.md` | 通知类通信操作 |
| `comm/TPUT_zh.md` | 远程写：把本地数据写入远端 NPU 内存（经 UB staging） |
| `comm/TPUT_ASYNC_zh.md` | 异步远程写 |
| `comm/TPUT_ASYNC_NOTIFY_zh.md` | 异步远程写 + 通知 |
| `comm/TREDUCE_zh.md` | 集合通信：从多个远端 NPU 收集数据并在本地做逐元素归约 |
| `comm/TSCATTER_zh.md` | 通信侧 scatter |
| `comm/TTEST_zh.md` | 测试类通信操作 |
| `comm/TWAIT_zh.md` | 等待类通信操作 |

**命名澄清**：§B.3 的“核间通信”族（`TALLOC`/`TFREE`/`TPOP`/`TPUSH`）是 **CV Pipe 的核内通道操作**（第 11A 章 §11A.1），**不是** NPU 间通信。真正的跨 NPU 通信是本节的 `TPUT`/`TGET`/`TBROADCAST`/`TREDUCE` 等（第 11B 章）。


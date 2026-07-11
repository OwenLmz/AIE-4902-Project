# 智慧校园图书馆智能位控系统 Final

这是课程期末版图书馆智能座位管理系统，提供图像算法、实时状态存储、API 和 Streamlit 展示的完整数据链路：

图片/视频/RTSP -> YOLO -> 座位 ROI -> 时间状态机 -> Redis/MySQL -> FastAPI -> Streamlit Dashboard。

## 期末版新增

- 视频与 RTSP 监控输入、30 秒可配置抽帧和断线重连。
- 基于真实时间的疑似占座计时，不按推理次数机械累加。
- Redis 正式字段与旧字段双写，MySQL 与 CSV 使用统一接口。
- FastAPI REST 接口、Redis WebSocket 推送及数据库降级读取。
- Streamlit API/CSV/JSON 三种数据源模式。
- 数据抽帧、预标注、校验、GPU 微调和座位级评估工具。

## 最终版功能

- YOLOv8 / mock 目标检测：识别 `person` 与书包、电脑、书本、水杯等物品。
- 座位映射：用 `seat_id + polygon` 将检测结果映射到具体座位。
- 座位状态机：`free`、`occupied`、`suspected`、`unavailable`。
- 人流统计 baseline：基于模拟闸机数据输出馆内人数和拥挤等级。
- 学生视图：
  - 数据来源与更新时间；
  - 当前人数 / 容量、空闲座位、拥挤等级、未来趋势提示；
  - 楼层与区域概览；
  - Polygon 座位布局；
  - 人流趋势图。
- 管理员视图基础版：
  - 管理概览；
  - 异常座位列表；
  - 异常座位选择；
  - Polygon 高亮定位；
  - 异常座位详情。

当前 Streamlit 管理员视图只做查看与定位；真实写操作通过 FastAPI 的管理员与申诉接口写入 MySQL，并同步 Redis，不生成前端假处理状态。

## 技术栈

- Python
- Ultralytics YOLOv8
- OpenCV
- Streamlit
- pandas
- JSON / CSV
- unittest

最终字段、Redis、MySQL 与 API 契约见 `docs/FINAL_DATA_CONTRACT.md`。

## 项目结构

```text
src/
  detection/        # YOLO / mock 检测逻辑
  seat_mapping/     # seat_id + polygon 映射
  state_machine/    # 座位状态机
  data/             # 示例座位与模拟闸机数据
  api/              # FastAPI 路由、MySQL/Redis/CSV 数据服务
  dashboard/        # Streamlit Dashboard
  utils/            # IO 与人流统计工具

docs/
  PRD.md
  TECH.md
  frontend_acceptance_report.md
  midterm_evidence_package.md
  git_safety_checklist.md

tests/
  fixtures/         # 独立测试夹具
  test_*.py

output/             # 本地运行输出，不建议提交 Git
```

## 数据来源说明

当前项目使用 mock / 示例数据：

- `src/data/seats.json`：示例座位布局与 polygon；
- `src/data/gate_flow.csv`：模拟闸机数据；
- `output/seat_status.json`：运行生成或已有的座位状态；
- `output/crowd_status.json`：运行生成或已有的人流状态。

Dashboard 通过 `src/dashboard/data_provider.py` 统一读取和清洗数据，UI 层不伪造默认人数、容量或预测数据。

## 如何准备 mock 数据

如果已有 `output/seat_status.json` 和 `output/crowd_status.json`，可以直接启动 Dashboard。

如需重新生成 mock 输出，可运行端到端 mock 流程：

```bash
python3 -m src.main --mock
```

注意：该命令会更新 `output/*.json`，并可能根据状态机逻辑累积无人有物持续时间。测试不会依赖这些运行输出，而是使用 `tests/fixtures/` 中的独立测试数据。

## 如何运行测试

```bash
python3 -m unittest discover
```

具体测试数量以命令输出为准；图像算法测试位于相邻的 `../图像算法/tests/`。

## 如何启动 FastAPI

先复制 `.env.example` 为 `.env` 并填写 MySQL 密码，然后运行：

```bash
python -m pip install -r requirements-api.txt
python run_api.py
```

健康检查与接口文档：

```text
http://127.0.0.1:8000/health
http://127.0.0.1:8000/docs
```

## 如何启动 Streamlit Dashboard

```bash
streamlit run src/dashboard/app.py
```

设置 `DASHBOARD_DATA_SOURCE=api` 时，Dashboard 从 FastAPI 读取数据；`csv` 和 `json` 模式保留为离线演示降级方案。

打开本地页面后，可以查看：

- 学生视图；
- 管理员视图；
- 5 秒自动刷新开关。

服务可用性也可以用以下命令检查：

```bash
curl -I http://localhost:8501
```

## 页面功能说明

### 学生视图

- 显示“模拟数据，仅用于原型验证”；
- 显示座位数据与人流数据更新时间；
- 显示当前馆内人数 / 总容量、空闲座位数、拥挤等级、未来 30 分钟趋势；
- 按楼层与区域展示区域概览；
- 按 `floor + zone + camera_id` 显示座位布局图；
- 不混合不同摄像头坐标系；
- 不展示检测细节、polygon 原始坐标、模型置信度或个人身份信息。

### 管理员视图

- 显示管理概览；
- 显示暂不可用与疑似占座数量；
- 显示实际座位使用率；
- 显示异常最多区域；
- 显示异常座位列表；
- 支持选择异常座位并高亮定位；
- 显示异常座位详情和检测依据。

管理员视图当前不提供处理按钮，不生成 `processing_status`、`operator`、`action_time`、`action_result`、`admin_note` 等假字段。

## 隐私保护说明

当前 MVP 不展示：

- 原始摄像头图像；
- 真实监控截图；
- 姓名；
- 学号；
- 校园卡号；
- 个人身份信息；
- 模型置信度；
- 密钥或环境变量。

不应提交到 Git 的内容包括：

- 原始视频；
- 真实监控抽帧；
- 真实闸机记录；
- 个人数据；
- 模型权重；
- `.env`；
- `.streamlit/secrets.toml`；
- `output/` 运行结果；
- 保密协议文件，除非小组明确确认可以提交。

## 当前 limitations

- 学校尚未提供生产 RTSP 地址和真实闸机接口，演示使用本地视频和模拟闸机数据。
- 自动预标注必须经过人工复核后才能作为正式测试真值。
- 未实现权限系统。
- 未做生产级部署、高并发或安全审计。

## Midterm evidence

中期证据材料见：

- `docs/frontend_acceptance_report.md`
- `docs/midterm_evidence_package.md`
- `docs/git_safety_checklist.md`

建议最终提交前按 `docs/midterm_evidence_package.md` 中的截图清单补充人工截图和录屏。

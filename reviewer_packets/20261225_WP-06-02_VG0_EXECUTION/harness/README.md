# WP-06-02 VG-0 Harness

本目录位于 `F:\DsBit-Validation\WP-06-02\harness`，物理独立于被测源码副本 `..\src-a250c59`。

- `config.json`: 固定环境、路径、合成数据前缀与安全边界配置。
- `vg0_build_synthetic_baseline.py`: 仅用于 VG-0 非破坏性合成数据基线建立，不运行 27 项验证用例。
- 运行方式：
  ```powershell
  $env:PYTHONDONTWRITEBYTECODE='1'
  $env:PYTHONPATH='F:\DsBit-Validation\WP-06-02\src-a250c59;F:\DsBit-Validation\WP-06-02\src-a250c59\src'
  & 'D:\Program Files (x86)\python\python.exe' 'F:\DsBit-Validation\WP-06-02\harness\vg0_build_synthetic_baseline.py'
  ```
- 约束：不连接 PostgreSQL/MySQL，不使用真实数据或凭据，不终止未登记进程，不修改被测源码文件。
# 动态 C++ IntelliSense 配置系统

## 概述

本配置系统可以自动检测 Python、PyTorch 和 CUDA 的安装路径，无需手动修改配置文件。

## 快速开始

### 立即更新配置

```bash
# 方法 1: 使用便捷脚本（推荐）
./.vscode/update_config.sh

# 方法 2: 直接运行 Python 脚本
python3 .vscode/generate_cpp_config.py

# 方法 3: 在 VSCode 中
# Ctrl+Shift+P -> Tasks: Run Task -> Update C++ IntelliSense Config
```

## 使用场景

### 场景 1: 切换了 Python 版本

```bash
# 例如从 Python 3.10 切换到 3.12
pyenv global 3.12
./.vscode/update_config.sh
```

### 场景 2: 重新安装了 PyTorch

```bash
# 使用 pip 安装
pip install torch

# 更新配置
./.vscode/update_config.sh
```

### 场景 3: 使用虚拟环境

```bash
# 激活虚拟环境
source venv/bin/activate

# 安装 PyTorch
pip install torch

# 更新配置
./.vscode/update_config.sh
```

### 场景 4: 使用 Conda 环境

```bash
# 激活 Conda 环境
conda activate myenv

# 安装 PyTorch
conda install pytorch -c pytorch

# 更新配置
./.vscode/update_config.sh
```

### 场景 5: 多机器协作

在不同的机器上，Python/PyTorch 可能安装在不同位置：

```bash
# 机器 A: /home/user/.pyenv/versions/3.12/...
# 机器 B: /usr/local/lib/python3.11/...
# 机器 C: /opt/conda/envs/pytorch/...

# 在任何机器上，只需运行：
./.vscode/update_config.sh
```

## 工作原理

配置系统通过 Python 的内置模块和 PyTorch API 动态获取信息：

1. **Python Include Path**: 使用 `sysconfig.get_path('include')`
2. **PyTorch Path**: 使用 `torch.__path__[0]`
3. **CUDA Path**: 使用 `torch.utils.cpp_extension._find_cuda_home()`
4. **CUDA Architecture**: 使用 `torch.cuda.get_device_capability()` 自动检测 GPU 架构

### CUDA 架构检测详情

脚本会：
- 检测系统中所有 GPU 的 Compute Capability
- 如果有多个 GPU，选择最高的架构版本
- 将 Compute Capability 转换为 `__CUDA_ARCH__` 格式（例如 8.0 → 800）
- 如果 CUDA 不可用或检测失败，使用默认值 800 (A100)

## 自动化集成

### Git Pre-commit Hook

如果团队成员使用不同的环境，可以在 `.git/hooks/post-checkout` 中添加：

```bash
#!/bin/bash
python3 .vscode/generate_cpp_config.py 2>/dev/null || true
```

### 在 .bashrc 或 .zshrc 中添加别名

```bash
# 添加到 ~/.bashrc 或 ~/.zshrc
alias update-cpp-config='python3 .vscode/generate_cpp_config.py'
```

### 在 VSCode 工作区启动时自动运行

创建 `.vscode/settings.json`（如果需要）：

```json
{
  "workbench.action.tasks.runTask": "Update C++ IntelliSense Config"
}
```

## 文件结构

```
.vscode/
├── c_cpp_properties.json      # C++ 配置文件（自动生成，不要手动编辑）
├── generate_cpp_config.py     # 主生成脚本
├── update_config.sh           # 便捷更新脚本
├── get_torch_paths.py         # 获取 Torch 路径（JSON）
├── setup_env.sh               # 环境变量设置脚本
├── tasks.json                 # VSCode 任务配置
└── README.md                  # 本文档
```

## 版本控制建议

### 推荐做法

将生成脚本加入版本控制，配置文件忽略或包含：

```gitignore
# .gitignore

# 选项 1: 忽略生成的配置（推荐用于多人协作）
.vscode/c_cpp_properties.json

# 选项 2: 包含配置文件（作为默认配置）
# 不添加到 .gitignore，团队成员可以运行脚本更新
```

### Git 配置

```bash
# 让每个开发者本地配置不被追踪
git update-index --assume-unchanged .vscode/c_cpp_properties.json

# 需要时恢复追踪
git update-index --no-assume-unchanged .vscode/c_cpp_properties.json
```

## 验证配置

### 检查路径是否正确

```bash
# 查看所有检测到的路径
python3 .vscode/generate_cpp_config.py

# 或使用 VSCode 任务
# Ctrl+Shift+P -> Tasks: Run Task -> Show Include Paths
```

### 验证头文件是否存在

```bash
# 检查 Torch 头文件
TORCH_PATH=$(python3 -c "import torch; print(torch.__path__[0])")
ls -la "$TORCH_PATH/include/torch/torch.h"

# 检查 Python 头文件
PYTHON_INCLUDE=$(python3 -c "import sysconfig; print(sysconfig.get_path('include'))")
ls -la "$PYTHON_INCLUDE/Python.h"
```

## 故障排除

### 问题 1: IntelliSense 仍然显示错误

**解决方案**:
1. 重新加载 VSCode 窗口: `Ctrl+Shift+P` -> `Developer: Reload Window`
2. 重置 IntelliSense 数据库: `Ctrl+Shift+P` -> `C/C++: Reset IntelliSense Database`
3. 检查 C++ 扩展是否已安装并启用

### 问题 2: 找不到 torch 模块

**解决方案**:
```bash
# 确认 PyTorch 已安装
python3 -c "import torch; print(torch.__version__)"

# 如果未安装
pip install torch
```

### 问题 3: CUDA 路径不正确

**解决方案**:
```bash
# 检查 CUDA 是否可用
python3 -c "import torch; print(torch.cuda.is_available())"

# 手动指定 CUDA 路径（如果需要）
export CUDA_HOME=/usr/local/cuda-11.8
./.vscode/update_config.sh
```

### 问题 4: 权限问题

**解决方案**:
```bash
# 确保脚本有执行权限
chmod +x .vscode/*.sh
chmod +x .vscode/*.py
```

## 高级配置

### CUDA 架构已自动检测

从现在开始，CUDA 架构会自动检测，无需手动配置！脚本会：

1. 检测所有 GPU 的 Compute Capability
2. 自动选择最高的架构版本
3. 在配置文件中设置正确的 `__CUDA_ARCH__` 值

常见 CUDA 架构对照：
- 750: RTX 20 系列 (Turing)
- 800: A100 (Ampere)
- 860: RTX 30 系列 (Ampere)
- 890: RTX 40 系列, H100 (Hopper)

如果需要强制使用特定架构（不推荐），可以修改 `generate_cpp_config.py` 中的 `get_cuda_arch()` 函数返回值。

### 添加额外的 Include 路径

编辑 `generate_cpp_config.py`，在 `includePath` 中添加：

```python
"includePath": [
    "${workspaceFolder}/**",
    python_include,
    torch_paths["torch_include"],
    torch_paths["torch_csrc_include"],
    cuda_paths["cuda_include"],
    cuda_paths["cuda_x86_include"],
    "/path/to/your/custom/include"  # 添加自定义路径
]
```

## 性能优化

### 限制符号索引范围

配置文件中的 `limitSymbolsToIncludedHeaders` 设置为 `true` 可以提高 IntelliSense 性能：

```json
"browse": {
  "limitSymbolsToIncludedHeaders": true
}
```

### IntelliSense 缓存

缓存位置在 `.vscode/.intellisense-cache`，如果遇到问题可以删除重建：

```bash
rm -rf .vscode/.intellisense-cache
```

## 团队协作建议

1. **提交脚本到 Git**: 确保 `.vscode/generate_cpp_config.py` 和 `.vscode/update_config.sh` 在版本控制中
2. **文档说明**: 在项目 README 中说明新成员需要运行配置脚本
3. **CI/CD 集成**: 在 CI 中也可以运行此脚本以验证配置正确性

## 贡献指南

如果需要扩展配置生成器支持更多场景：

1. 编辑 `generate_cpp_config.py`
2. 添加新的路径检测函数
3. 更新 `generate_config()` 函数
4. 测试并更新文档

## 参考资料

- [PyTorch C++ Extension Guide](https://pytorch.org/tutorials/advanced/cpp_extension.html)
- [VSCode C++ Configuration](https://code.visualstudio.com/docs/cpp/config-linux)
- [Python sysconfig Documentation](https://docs.python.org/3/library/sysconfig.html)

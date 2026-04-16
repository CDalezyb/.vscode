#!/bin/bash
# 获取 Python include 路径
PYTHON_INCLUDE=$(python3 -c "import sysconfig; print(sysconfig.get_path('include'))")

# 获取 Torch 路径
TORCH_PATH=$(python3 -c "import torch; print(torch.__path__[0])")
TORCH_INCLUDE="${TORCH_PATH}/include"
TORCH_CSRC_INCLUDE="${TORCH_PATH}/include/torch/csrc/api/include"

# 获取 CUDA 路径
CUDA_PATH=$(python3 -c "import torch; print(torch.utils.cpp_extension._find_cuda_home() if torch.cuda.is_available() else '/usr/local/cuda')" 2>/dev/null || echo "/usr/local/cuda")

# 导出为环境变量
export PYTHON_INCLUDE_PATH="$PYTHON_INCLUDE"
export TORCH_INCLUDE_PATH="$TORCH_INCLUDE"
export TORCH_CSRC_INCLUDE_PATH="$TORCH_CSRC_INCLUDE"
export CUDA_INCLUDE_PATH="$CUDA_PATH/include"

# 打印路径（用于调试）
echo "Python Include: $PYTHON_INCLUDE_PATH"
echo "Torch Include: $TORCH_INCLUDE_PATH"
echo "Torch CSRC Include: $TORCH_CSRC_INCLUDE_PATH"
echo "CUDA Include: $CUDA_INCLUDE_PATH"

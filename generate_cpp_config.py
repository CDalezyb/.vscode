#!/usr/bin/env python3
"""
动态生成 c_cpp_properties.json 配置文件
使用方法: python3 .vscode/generate_cpp_config.py
"""
import json
import os
import sys
import sysconfig

def get_python_include():
    """获取 Python include 路径"""
    return sysconfig.get_path('include')

def get_torch_paths():
    """获取 Torch 相关路径"""
    try:
        import torch
        torch_path = torch.__path__[0]
        return {
            "torch_include": os.path.join(torch_path, "include"),
            "torch_csrc_include": os.path.join(torch_path, "include", "torch", "csrc", "api", "include")
        }
    except ImportError:
        print("警告: 未找到 torch，使用默认路径", file=sys.stderr)
        return {
            "torch_include": "/usr/local/lib/python3.12/dist-packages/torch/include",
            "torch_csrc_include": "/usr/local/lib/python3.12/dist-packages/torch/include/torch/csrc/api/include"
        }

def get_cuda_paths():
    """获取 CUDA 路径"""
    try:
        import torch
        if torch.cuda.is_available():
            cuda_home = torch.utils.cpp_extension._find_cuda_home()
            if cuda_home:
                return {
                    "cuda_include": os.path.join(cuda_home, "include"),
                    "cuda_x86_include": os.path.join(cuda_home, "targets", "x86_64-linux", "include")
                }
    except:
        pass
    
    # 默认路径
    return {
        "cuda_include": "/usr/local/cuda/include",
        "cuda_x86_include": "/usr/local/cuda/targets/x86_64-linux/include"
    }

def get_cuda_arch():
    """自动检测 CUDA 架构（多 GPU 时选择最高的）"""
    try:
        import torch
        if torch.cuda.is_available():
            max_arch = 0
            gpu_count = torch.cuda.device_count()
            
            for i in range(gpu_count):
                capability = torch.cuda.get_device_capability(i)
                # 转换为 __CUDA_ARCH__ 格式 (例如: (8, 0) -> 800)
                arch = capability[0] * 100 + capability[1] * 10
                max_arch = max(max_arch, arch)
            
            if max_arch > 0:
                return str(max_arch)
    except Exception as e:
        print(f"警告: 无法检测 CUDA 架构: {e}", file=sys.stderr)
    
    # 如果无法检测，返回默认值
    return "800"  # 默认 A100

def get_arch_description(arch):
    """获取架构描述"""
    arch_map = {
        "750": "RTX 20 系列 (Turing)",
        "800": "A100 (Ampere)",
        "860": "RTX 30 系列 (Ampere)",
        "890": "RTX 40 系列, H100 (Hopper)",
        "900": "未来架构 (Blackwell)"
    }
    return arch_map.get(arch, f"架构 {arch}")

def generate_config():
    """生成完整的配置"""
    python_include = get_python_include()
    torch_paths = get_torch_paths()
    cuda_paths = get_cuda_paths()
    cuda_arch = get_cuda_arch()  # 自动检测 CUDA 架构
    
    config = {
        "configurations": [
            {
                "name": "Linux",
                "includePath": [
                    "${workspaceFolder}/**",
                    python_include,
                    torch_paths["torch_include"],
                    torch_paths["torch_csrc_include"],
                    cuda_paths["cuda_include"],
                    cuda_paths["cuda_x86_include"]
                ],
                "defines": [
                    f"__CUDA_ARCH__={cuda_arch}",
                    "TORCH_API=",
                    "TORCH_EXTENSION_NAME=",
                    "_GLIBCXX_USE_CXX11_ABI=0"
                ],
                "compilerPath": "/usr/bin/g++",
                "cStandard": "c17",
                "cppStandard": "c++17",
                "intelliSenseMode": "linux-gcc-x64",
                "compilerArgs": [
                    "-fPIC"
                ],
                "browse": {
                    "path": [
                        "${workspaceFolder}/**",
                        python_include,
                        torch_paths["torch_include"],
                        torch_paths["torch_csrc_include"],
                        cuda_paths["cuda_include"]
                    ],
                    "limitSymbolsToIncludedHeaders": True
                }
            }
        ],
        "version": 4
    }
    
    return config

def main():
    config = generate_config()
    
    # 获取脚本所在目录
    script_dir = os.path.dirname(os.path.abspath(__file__))
    config_path = os.path.join(script_dir, "c_cpp_properties.json")
    
    # 写入配置文件
    with open(config_path, 'w', encoding='utf-8') as f:
        json.dump(config, f, indent=2)
    
    print(f"配置文件已生成: {config_path}")
    print("\n检测到的路径:")
    print(f"  Python Include: {get_python_include()}")
    torch_paths = get_torch_paths()
    print(f"  Torch Include: {torch_paths['torch_include']}")
    print(f"  Torch CSRC Include: {torch_paths['torch_csrc_include']}")
    cuda_paths = get_cuda_paths()
    print(f"  CUDA Include: {cuda_paths['cuda_include']}")
    
    # 显示 CUDA 架构信息
    cuda_arch = get_cuda_arch()
    print(f"\nCUDA 架构:")
    print(f"  __CUDA_ARCH__: {cuda_arch} ({get_arch_description(cuda_arch)})")
    
    # 显示 GPU 详细信息
    try:
        import torch
        if torch.cuda.is_available():
            gpu_count = torch.cuda.device_count()
            print(f"\nGPU 信息:")
            print(f"  检测到 {gpu_count} 个 GPU")
            for i in range(gpu_count):
                name = torch.cuda.get_device_name(i)
                cap = torch.cuda.get_device_capability(i)
                arch = cap[0] * 100 + cap[1] * 10
                print(f"  GPU {i}: {name} (Compute Capability {cap[0]}.{cap[1]}, Arch={arch})")
        else:
            print(f"\nGPU 信息: CUDA 不可用，使用默认架构 {cuda_arch}")
    except Exception as e:
        print(f"\nGPU 信息: 无法获取 ({e})")

if __name__ == "__main__":
    main()

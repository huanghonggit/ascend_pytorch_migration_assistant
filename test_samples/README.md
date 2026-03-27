# 测试样例

本目录包含用于测试迁移助手的 PyTorch CUDA 代码样例。

## 文件说明

- `sample_cuda_training.py` - 包含多种 CUDA API 使用的训练代码

## 包含的 CUDA API

该文件展示了以下需要迁移的 API：

1. **设备管理**：
   - `torch.cuda.is_available()`
   - `torch.cuda.current_device()`
   - `torch.cuda.get_device_name()`
   - `torch.cuda.set_device()`
   - `.to('cuda')`

2. **混合精度**：
   - `torch.cuda.amp.autocast`
   - `torch.cuda.amp.GradScaler`

3. **内存管理**：
   - `torch.cuda.empty_cache()`
   - `torch.cuda.memory_allocated()`
   - `torch.cuda.memory_reserved()`

## 使用方法

1. 启动迁移助手 Web UI
2. 在首页输入项目路径：`test_samples/`
3. 点击「开始分析」
4. 查看分析结果
5. 选择文件执行迁移

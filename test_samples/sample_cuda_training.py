# -*- coding: utf-8 -*-
"""
PyTorch CUDA 训练代码示例
用于测试迁移助手功能
"""

import torch
import torch.nn as nn
import torch.optim as optim
from torch.cuda.amp import autocast, GradScaler


class SimpleModel(nn.Module):
    """简单模型"""
    def __init__(self):
        super(SimpleModel, self).__init__()
        self.fc = nn.Linear(10, 10)

    def forward(self, x):
        return self.fc(x)


def train_epoch(model, data_loader, optimizer, device):
    """训练一个epoch"""
    model.train()
    total_loss = 0

    # 检查CUDA是否可用
    if torch.cuda.is_available():
        print(f"Using device: {torch.cuda.current_device()}")
        print(f"Device name: {torch.cuda.get_device_name(0)}")

    # 创建GradScaler用于混合精度训练
    scaler = GradScaler()

    for batch_data, batch_labels in data_loader:
        # 将数据移到GPU
        batch_data = batch_data.to(device)
        batch_labels = batch_labels.to(device)

        optimizer.zero_grad()

        # 使用混合精度训练
        with autocast():
            outputs = model(batch_data)
            loss = nn.functional.cross_entropy(outputs, batch_labels)

        # 反向传播
        scaler.scale(loss).backward()
        scaler.step(optimizer)
        scaler.update()

        total_loss += loss.item()

    return total_loss / len(data_loader)


def main():
    """主函数"""
    # 检查CUDA可用性
    if not torch.cuda.is_available():
        print("CUDA is not available!")
        return

    # 设置设备
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    torch.cuda.set_device(0)

    # 创建模型
    model = SimpleModel().to(device)

    # 创建优化器
    optimizer = optim.Adam(model.parameters(), lr=0.001)

    # 创建假数据
    data_loader = [
        (torch.randn(32, 10), torch.randint(0, 10, (32,)))
        for _ in range(10)
    ]

    # 训练
    loss = train_epoch(model, data_loader, optimizer, device)
    print(f"Training loss: {loss}")

    # 清理缓存
    torch.cuda.empty_cache()

    # 打印内存使用
    print(f"Memory allocated: {torch.cuda.memory_allocated() / 1024**2:.2f} MB")
    print(f"Memory reserved: {torch.cuda.memory_reserved() / 1024**2:.2f} MB")


if __name__ == "__main__":
    main()

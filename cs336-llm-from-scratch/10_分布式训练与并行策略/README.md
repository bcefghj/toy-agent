# 第10章：分布式训练与并行策略

> **本章目标：** 理解多GPU训练的核心概念，实现数据并行（DDP），这是CS336作业2的第二个核心任务。

---

## 1. 为什么需要分布式训练？

单张 GPU 的限制：
- 显存限制：A100有80GB，但70B模型光存参数就需要 70B × 2bytes (fp16) = 140GB
- 训练速度：想在合理时间内训练大模型，需要多卡并行

---

## 2. 三种并行策略

### 2.1 数据并行（Data Parallelism，DP/DDP）

**思想：** 每张GPU存完整模型，将数据分批分给各GPU，梯度同步后更新。

```
GPU0: [完整模型] + batch[0:32]   → 计算梯度
GPU1: [完整模型] + batch[32:64]  → 计算梯度
GPU2: [完整模型] + batch[64:96]  → 计算梯度
                  ↓ AllReduce（梯度取平均）
所有GPU同步更新参数
```

**适用：** 模型能放进单卡显存

### 2.2 张量并行（Tensor Parallelism，TP）

**思想：** 将单个层的权重矩阵切分到多卡。

```
原始 Linear(1024, 4096):
GPU0: Linear(1024, 2048)  处理 W 的左半部分
GPU1: Linear(1024, 2048)  处理 W 的右半部分
→ AllReduce 合并结果
```

**适用：** 单层参数量大，超过单卡显存

### 2.3 流水线并行（Pipeline Parallelism，PP）

**思想：** 将不同层分配到不同GPU，形成流水线。

```
GPU0: 第1-12层
GPU1: 第13-24层
GPU2: 第25-36层
GPU3: 第37-48层
```

**问题：** 存在"bubble"（GPU空闲等待）

---

## 3. DDP 从零实现（CS336 作业2）

### 3.1 AllReduce 的原理

AllReduce = 所有进程的张量求和/平均，结果广播给所有进程。

```
进程0: [1, 2, 3]
进程1: [4, 5, 6]
进程2: [7, 8, 9]
    ↓ AllReduce（求和）
所有进程: [12, 15, 18]
```

### 3.2 简单的 DDP 实现

```python
import torch
import torch.distributed as dist
import torch.multiprocessing as mp

class SimpleDDP(torch.nn.Module):
    """
    简化版 DDP 实现（CS336 作业2风格）
    真实的 torch.nn.parallel.DistributedDataParallel 更复杂，
    包含通信和计算重叠等优化
    """
    
    def __init__(self, module: torch.nn.Module):
        super().__init__()
        self.module = module
        
        # 广播初始参数，确保所有进程从相同参数开始
        for param in self.module.parameters():
            dist.broadcast(param.data, src=0)
        
        # 注册 backward hook：每当某个参数的梯度计算完成时，
        # 立即发起异步 AllReduce（计算和通信重叠！）
        self._register_grad_hooks()
    
    def _register_grad_hooks(self):
        self._handles = []
        for param in self.module.parameters():
            if param.requires_grad:
                def hook(grad, param=param):
                    # 对梯度做 AllReduce（求平均）
                    handle = dist.all_reduce(grad, op=dist.ReduceOp.AVG, async_op=True)
                    self._handles.append(handle)
                    return grad
                param.register_hook(hook)
    
    def forward(self, *args, **kwargs):
        return self.module(*args, **kwargs)
    
    def finish_grad_sync(self):
        """等待所有异步 AllReduce 完成"""
        for handle in self._handles:
            handle.wait()
        self._handles.clear()


def train_ddp_worker(rank: int, world_size: int, model_fn, data_fn):
    """每个 GPU 上运行的训练函数"""
    
    # 初始化进程组
    dist.init_process_group(
        backend='nccl',  # NVIDIA GPU 用 NCCL，CPU 用 gloo
        rank=rank,
        world_size=world_size,
    )
    
    # 设置当前 GPU
    torch.cuda.set_device(rank)
    device = torch.device(f'cuda:{rank}')
    
    # 创建模型并包装 DDP
    model = model_fn().to(device)
    ddp_model = SimpleDDP(model)
    
    optimizer = torch.optim.AdamW(ddp_model.parameters(), lr=1e-4)
    
    # 训练循环
    for step, (x, y) in enumerate(data_fn(rank, world_size)):
        x, y = x.to(device), y.to(device)
        
        optimizer.zero_grad()
        logits, loss = ddp_model(x, y)
        loss.backward()
        
        # 等待梯度同步完成
        ddp_model.finish_grad_sync()
        
        # 梯度裁剪
        torch.nn.utils.clip_grad_norm_(ddp_model.parameters(), 1.0)
        
        optimizer.step()
        
        if rank == 0 and step % 100 == 0:  # 只有主进程打印
            print(f"Step {step}, Loss: {loss.item():.4f}")
    
    dist.destroy_process_group()


# 启动多进程训练
def launch_ddp_training(model_fn, data_fn, num_gpus=4):
    mp.spawn(
        train_ddp_worker,
        args=(num_gpus, model_fn, data_fn),
        nprocs=num_gpus,
        join=True,
    )
```

### 3.3 ZeRO 优化（了解原理）

ZeRO（Zero Redundancy Optimizer）是 DeepSpeed 提出的内存优化技术：

```
标准DDP：每张GPU存 [参数 + 梯度 + 优化器状态]
            参数 = 1x，梯度 = 1x，Adam优化器状态 = 2x
            总计每卡 4x 模型大小

ZeRO-1：只分片优化器状态，每卡节省 4x/num_gpus
ZeRO-2：分片梯度 + 优化器状态
ZeRO-3：分片参数 + 梯度 + 优化器状态（真正的模型并行）
```

---

## 4. 面试题

**Q：DDP 和 DP（DataParallel）的区别？**

A：
- **DP**（旧版）：单进程多线程，GIL 限制 Python 性能，有一个主 GPU 负责汇总，负载不均衡
- **DDP**（新版）：多进程，每进程绑定一张 GPU，通过 NCCL 通信，性能更好，负载均衡
- 实际训练必用 DDP

**Q：为什么 DDP 要在 backward hook 中发起 AllReduce，而不是在 backward 结束后？**

A：这是**计算-通信重叠（overlap）优化**。当靠近输出层的参数梯度算完时，立即发起 AllReduce 通信，此时网络还在计算更早层的梯度。通信和计算并发执行，隐藏了通信延迟，训练效率更高。

**→ 下一章：[Scaling Laws缩放定律](../11_Scaling_Laws缩放定律/README.md)**

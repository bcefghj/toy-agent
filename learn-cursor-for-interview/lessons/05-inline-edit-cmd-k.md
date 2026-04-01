# 第 05 课：Cmd+K 内联编辑——选中就能改

> **学习目标：** 掌握 Cmd+K 功能，能对选中的代码进行精确修改、重写和解释

---

## 🎯 什么是 Cmd+K 内联编辑？

Tab 补全是"AI 主动给建议"，而 **Cmd+K 是"你主动要求 AI 修改"**。

操作步骤：
1. 选中你想修改的代码（或不选，AI 修改光标所在行）
2. 按 `Cmd + K`（Mac）或 `Ctrl + K`（Windows）
3. 在出现的输入框里，用中文描述你想要的修改
4. 按 Enter，AI 直接在代码里修改

---

## 🔑 Cmd+K 和 Cmd+L 的区别

| 功能 | Cmd+K（内联编辑）| Cmd+L（聊天）|
|------|-----------------|------------|
| 使用场景 | 我要改这段代码 | 我要问关于代码的问题 |
| 结果 | 直接在代码里修改 | 在侧边栏显示回答 |
| 最适合 | 精确修改、重构 | 学习、解释、探索 |

**记忆口诀：K = 直接改，L = 聊聊天**

---

## 💻 实际使用演示

### 场景 1：修改函数逻辑

你有这段代码：
```python
def get_discount(price):
    if price > 100:
        return price * 0.9
    return price
```

**你的操作：**
1. 选中整个函数
2. 按 `Cmd + K`
3. 输入："增加一个条件，价格超过 200 再打 8 折，超过 300 打 7 折"
4. 按 Enter

**AI 修改后：**
```python
def get_discount(price):
    if price > 300:
        return price * 0.7
    elif price > 200:
        return price * 0.8
    elif price > 100:
        return price * 0.9
    return price
```

---

### 场景 2：修改代码风格

```javascript
// 旧代码（用了很多 var 和普通函数）
var getUserName = function(user) {
    var name = user.firstName + ' ' + user.lastName;
    return name;
}
```

选中，Cmd+K，输入："改成现代 JavaScript 风格，用 const 和箭头函数"

```javascript
// AI 修改后
const getUserName = (user) => `${user.firstName} ${user.lastName}`;
```

---

### 场景 3：添加错误处理

```python
def read_file(filename):
    with open(filename) as f:
        return f.read()
```

选中，Cmd+K，输入："添加错误处理，文件不存在时返回 None 并打印错误信息"

```python
def read_file(filename):
    try:
        with open(filename) as f:
            return f.read()
    except FileNotFoundError:
        print(f"错误：文件 '{filename}' 不存在")
        return None
```

---

### 场景 4：不选代码，直接生成

有时候你不想选已有代码，想在空白处生成新代码：

1. 把光标放在空白行
2. 按 `Cmd + K`
3. 输入："写一个冒泡排序的函数"
4. AI 会在这里生成代码

---

## 🔍 Cmd+K 的特殊用法：解释代码

选中一段你看不懂的代码：

```python
result = sorted(filter(lambda x: x % 2 == 0, numbers), key=lambda x: -x)
```

按 `Cmd + K`，输入："用中文解释这行代码是什么意思"

AI 会直接在代码旁边或上方添加注释解释！

---

## ✅ 接受/拒绝 AI 的修改

AI 修改完代码后，你会看到 **diff 视图**（绿色 = 新增，红色 = 删除）：

```diff
- def get_discount(price):
-     if price > 100:
-         return price * 0.9
-     return price
+ def get_discount(price):
+     if price > 300:
+         return price * 0.7
+     elif price > 200:
+         return price * 0.8
+     elif price > 100:
+         return price * 0.9
+     return price
```

然后你可以：
- 点击 **Accept**（接受）= 保留修改
- 点击 **Reject**（拒绝）= 撤销修改，回到原来的代码
- 点击 **Accept All Files** = 接受所有文件的修改

---

## 🎯 Cmd+K 的最佳实践

### ✅ 好的提示方式

- **"把这个 for 循环改成列表推导式"**（具体、有目标）
- **"添加参数验证，如果 age 不是整数就抛出 TypeError"**（明确条件）
- **"把所有 print 改成 logging.info"**（清楚的批量操作）
- **"用中文给每行代码添加注释"**（格式化任务）

### ❌ 不好的提示方式

- **"改进这段代码"**（太模糊，AI 不知道改什么）
- **"让代码更好"**（没有明确方向）

---

## 🚀 10 个常用的 Cmd+K 指令

1. `"添加错误处理"`
2. `"添加类型注解"`
3. `"写单元测试"`
4. `"添加中文注释"`
5. `"简化这段代码"`
6. `"把函数拆分成更小的函数"`
7. `"改成异步写法"`
8. `"添加日志记录"`
9. `"用英文变量名替换中文变量名"`
10. `"添加参数默认值"`

---

## ✅ 本课检查清单

- [ ] 会用 Cmd+K 修改选中的代码
- [ ] 会看懂 diff 视图（绿色/红色）
- [ ] 知道如何接受和拒绝 AI 的修改
- [ ] 完成了至少 2 个场景练习

---

## 🎯 课后作业

创建 `buggy_code.py`，放入以下有问题的代码，然后用 Cmd+K 修复它们：

```python
# 问题1：这个函数有 bug（除以零会报错）
def divide(a, b):
    return a / b

# 问题2：这个函数逻辑写反了
def is_adult(age):
    if age < 18:
        return True
    return False

# 问题3：这段代码太复杂，需要简化
def get_first_even(numbers):
    result = None
    for i in range(len(numbers)):
        if numbers[i] % 2 == 0:
            result = numbers[i]
            break
    return result
```

使用 Cmd+K：
1. 给 divide 函数添加除以零的处理
2. 修正 is_adult 的逻辑
3. 简化 get_first_even

---

## ➡️ 下一课

[第 06 课：Cmd+L AI 对话——像聊天一样写代码](06-ai-chat-cmd-l.md)

# 第11课：给你的 Agent 加一个新工具

> **核心一句话**：扩展工具库是 AI Agent 开发的核心技能，也是面试时最有力的实战经验。

---

## 🎯 本课目标

完成本课后，你能：
1. 完全理解工具的实现原理
2. 独立开发一个新工具并集成到 OpenManus
3. 在面试中说："我给 OpenManus 扩展了 XXX 工具"

---

## 📋 工具开发的四个步骤

```
1. 设计工具
   └── 确定：做什么、输入什么、输出什么

2. 实现工具类
   └── 继承 BaseTool，实现 execute() 方法

3. 注册工具
   └── 让 Agent 知道这个工具的存在

4. 测试验证
   └── 运行并观察 Agent 是否正确使用了工具
```

---

## 🛠️ 案例一：开发一个"天气查询"工具

### 第一步：设计

```
工具名称：get_weather
功能：查询指定城市的实时天气
输入：
  - city（必填）：城市名称，如"北京"
  - unit（选填）：温度单位，"celsius"或"fahrenheit"，默认celsius
输出：天气信息字符串，包含温度、天气状况、湿度
```

### 第二步：实现

在 `app/tool/` 目录下创建 `weather.py`：

```python
# app/tool/weather.py

import aiohttp
from app.tool.base import BaseTool

class GetWeather(BaseTool):
    name = "get_weather"
    description = """
    查询指定城市的实时天气信息。
    当用户询问天气、需要天气数据做决策时使用此工具。
    例如：旅行规划、户外活动建议、衣物选择建议等场景。
    """
    
    # 定义参数（这会自动生成 JSON Schema）
    parameters = {
        "type": "object",
        "properties": {
            "city": {
                "type": "string",
                "description": "要查询天气的城市名称，如'北京'、'上海'、'Tokyo'"
            },
            "unit": {
                "type": "string",
                "enum": ["celsius", "fahrenheit"],
                "description": "温度单位，默认为摄氏度(celsius)",
                "default": "celsius"
            }
        },
        "required": ["city"]
    }
    
    async def execute(self, city: str, unit: str = "celsius") -> str:
        """
        查询天气的具体实现
        使用免费的 wttr.in API（无需 Key）
        """
        try:
            # wttr.in 提供免费天气API
            url = f"https://wttr.in/{city}?format=j1&lang=zh"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=10) as response:
                    if response.status != 200:
                        return f"无法获取 {city} 的天气信息，请检查城市名称"
                    
                    data = await response.json()
                    
                    # 解析天气数据
                    current = data['current_condition'][0]
                    temp_c = current['temp_C']
                    temp_f = current['temp_F']
                    weather_desc = current['lang_zh'][0]['value']
                    humidity = current['humidity']
                    wind_speed = current['windspeedKmph']
                    
                    # 根据单位选择温度
                    temp = f"{temp_c}°C" if unit == "celsius" else f"{temp_f}°F"
                    
                    return f"""
{city} 实时天气：
🌡️ 温度：{temp}
🌤️ 天气：{weather_desc}
💧 湿度：{humidity}%
💨 风速：{wind_speed} km/h
                    """.strip()
                    
        except Exception as e:
            return f"查询天气时出错：{str(e)}"
```

### 第三步：注册工具

找到 Agent 初始化工具的地方（通常在 `app/agent/manus.py`），添加你的工具：

```python
# app/agent/manus.py（简化版）

from app.tool.weather import GetWeather  # 导入你的工具

class Manus(ToolCallAgent):
    
    def __init__(self):
        super().__init__()
        
        # 注册所有工具
        self.tools = [
            Bash(),
            PythonExecute(),
            BrowserUseTool(),
            FileOperators(),
            GetWeather(),       # ← 添加你的天气工具！
            # ... 其他工具
        ]
```

### 第四步：测试

运行 OpenManus，输入：
```
今天北京适合出去骑行吗？帮我查一下天气
```

观察 Agent 是否会调用你的 `get_weather` 工具。

---

## 🛠️ 案例二：开发一个"汇率查询"工具

```python
# app/tool/currency.py

import aiohttp
from app.tool.base import BaseTool

class GetExchangeRate(BaseTool):
    name = "get_exchange_rate"
    description = """
    查询货币汇率。当用户需要货币换算、了解汇率时使用。
    支持全球主要货币（USD美元、EUR欧元、JPY日元、CNY人民币等）
    """
    
    parameters = {
        "type": "object",
        "properties": {
            "from_currency": {
                "type": "string",
                "description": "源货币代码，如 USD、EUR、JPY、CNY"
            },
            "to_currency": {
                "type": "string", 
                "description": "目标货币代码，如 USD、EUR、JPY、CNY"
            },
            "amount": {
                "type": "number",
                "description": "要换算的金额，默认为1",
                "default": 1
            }
        },
        "required": ["from_currency", "to_currency"]
    }
    
    async def execute(
        self, 
        from_currency: str, 
        to_currency: str,
        amount: float = 1
    ) -> str:
        """使用免费的 ExchangeRate-API"""
        try:
            url = f"https://api.exchangerate-api.com/v4/latest/{from_currency.upper()}"
            
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as response:
                    data = await response.json()
                    
                    rate = data['rates'].get(to_currency.upper())
                    if not rate:
                        return f"不支持的货币代码：{to_currency}"
                    
                    result = amount * rate
                    return f"{amount} {from_currency.upper()} = {result:.2f} {to_currency.upper()}（汇率：{rate:.4f}）"
                    
        except Exception as e:
            return f"查询汇率失败：{str(e)}"
```

---

## ✅ 好的工具描述 vs 差的工具描述

工具的 `description` 非常重要，它决定 LLM 能不能正确判断"什么时候用这个工具"：

**❌ 差的描述**：
```python
description = "获取天气"
```
太简单，LLM 不知道什么情况下用、能获取什么信息。

**✅ 好的描述**：
```python
description = """
查询指定城市的实时天气信息，包括温度、天气状况、湿度和风速。

使用场景：
- 用户询问某地天气
- 需要根据天气决定穿什么、做什么活动
- 旅行规划时需要了解目的地天气
- 户外活动前的天气预判

注意：提供实时数据，可支持全球大多数城市。
"""
```

---

## 🎯 面试亮点：你能说什么？

有了这节课的实战，面试时你可以说：

> "我在 OpenManus 基础上扩展了工具库，实现了天气查询和汇率转换两个自定义工具。
> 
> 具体实现是：继承 BaseTool 基类，在 execute() 方法中调用外部 API，
> 通过 JSON Schema 定义工具参数让 LLM 能正确理解和调用。
> 
> 有趣的是，工具描述（description）的质量直接影响 LLM 调用工具的准确率，
> 描述越清晰，Agent 选择工具就越精准。"

这个回答展示了：架构理解 + 动手实现 + 思考洞察。

---

## 💭 思考题

1. 为什么工具要设计成异步的（`async def execute`）？同步工具有什么问题？
2. 如果工具调用外部 API 超时了，你会怎么处理？（提示：try/except + timeout）
3. 你最想给 AI Agent 添加什么工具？为什么？

---

## 📝 本课小结

| 步骤 | 内容 |
|------|------|
| 设计 | 确定工具名、功能、输入输出 |
| 实现 | 继承BaseTool，实现execute()，定义parameters |
| 注册 | 在Agent初始化时添加工具实例 |
| 测试 | 运行Agent，验证工具是否被正确调用 |
| 关键 | description要详细准确，LLM靠它决定何时用工具 |

---

## ➡️ 下一课预告

[第12课：多 Agent 协作 —— 让 AI 们分工合作](../lesson-12/README.md)

一个 Agent 处理一个任务，多个 Agent 协作处理复杂系统——这就是 Multi-Agent 架构。

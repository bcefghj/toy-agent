# 第13节：API 集成项目

> 用 Claude Code 快速集成第三方 API，构建真实可用的服务

---

## 🎯 本节目标

- 用 Claude Code 集成真实第三方 API
- 学会处理认证、错误、重试逻辑
- 构建一个天气 + 新闻聚合应用

---

## 🌐 项目：个人信息聚合仪表板

我们将集成以下免费 API：
- **OpenWeatherMap**：天气数据（免费）
- **NewsAPI**：新闻数据（免费）
- **ExchangeRate-API**：汇率数据（免费）

---

## 第一步：项目初始化

```bash
mkdir info-dashboard
cd info-dashboard
claude

> 帮我创建一个信息聚合仪表板项目，使用 Node.js + Express：

【项目结构】
info-dashboard/
├── src/
│   ├── services/
│   │   ├── weatherService.js    # 天气 API
│   │   ├── newsService.js       # 新闻 API
│   │   └── exchangeService.js   # 汇率 API
│   ├── routes/
│   │   └── dashboard.js
│   └── app.js
├── .env.example                 # 环境变量模板（不含真实密钥）
├── .env                         # 真实环境变量（gitignore）
└── package.json

【技术要求】
- 使用 axios 发送 HTTP 请求
- 用 dotenv 管理 API Keys
- 实现简单的缓存（避免频繁请求 API）
- 所有 API 调用都有错误处理和重试机制
- 最终接口：GET /api/dashboard?city=Beijing&lang=zh
```

---

## 第二步：API 集成

```bash
> 现在来实现 weatherService.js：

API 文档：
- 接口：https://api.openweathermap.org/data/2.5/weather
- 参数：q（城市名）、appid（API key）、lang（语言）、units=metric
- 我的 API Key 存在 .env 的 WEATHER_API_KEY 变量

要求：
1. 获取：城市名、温度、体感温度、天气描述、湿度、风速
2. 缓存 10 分钟（避免重复请求）
3. 请求失败时重试 3 次（每次间隔 1 秒）
4. 如果全部失败，返回友好的错误信息
5. 加中文注释
```

---

## 关键：错误处理模式

```bash
> 帮我写一个通用的 API 请求封装，包含：

1. 自动重试（指数退避：1s, 2s, 4s）
2. 超时设置（5秒）
3. 统一的错误格式：
   {
     success: false,
     error: '错误类型',
     message: '用户友好的中文描述',
     retryable: true/false  // 是否值得重试
   }
4. 请求/响应日志
5. Rate Limit 处理（当 API 返回 429 时，等待后重试）
```

---

## 第三步：测试 API 集成

```bash
> 为 weatherService.js 写测试：
  
  1. 用 jest 的 mock 功能模拟 axios 请求
  2. 测试正常情况
  3. 测试 API 返回 404（城市不存在）
  4. 测试网络超时
  5. 测试重试逻辑（模拟前两次失败，第三次成功）
```

---

## 🔑 API Key 安全管理

```bash
# .env.example（提交到 git，不含真实值）
WEATHER_API_KEY=your_openweathermap_api_key
NEWS_API_KEY=your_newsapi_key
EXCHANGE_API_KEY=your_exchangerate_api_key

# .env（不提交到 git，含真实值）
WEATHER_API_KEY=abc123...
NEWS_API_KEY=def456...
EXCHANGE_API_KEY=ghi789...
```

---

## 📊 最终成果展示

```bash
# 运行服务器
npm run dev

# 测试接口
curl http://localhost:3000/api/dashboard?city=Shanghai

# 预期响应
{
  "success": true,
  "data": {
    "weather": {
      "city": "上海",
      "temp": 22,
      "feels_like": 21,
      "description": "多云",
      "humidity": 65,
      "wind_speed": 3.5
    },
    "news": [...最新5条新闻...],
    "exchange": {
      "USD": 7.24,
      "EUR": 7.89,
      "JPY": 0.048
    }
  },
  "cached": false,
  "timestamp": "2026-03-29T10:00:00Z"
}
```

---

## 📝 本节小结

1. API 集成的关键：错误处理、重试、缓存、安全
2. 用 `.env` + `.env.example` 管理密钥
3. 错误处理要友好：用户看到的应该是中文描述，不是技术错误
4. 缓存是必要的：避免超出 API 的免费限额

---

## ✏️ 课后练习

1. 完成整个仪表板项目，能真正运行起来
2. 添加一个新的 API 集成：用 IP 地址自动检测用户城市
3. 让 Claude 写完整的 API 文档（Swagger/OpenAPI 格式）

---

## ➡️ 下一节

[第14节：前端项目实战 →](../14-前端项目实战/README.md)

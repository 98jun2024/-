# 北京房源信息分析预测系统

## 项目概述

本项目是一个完整的房地产数据分析和房价预测系统，包括以下功能：
- **数据爬取**：自动爬取链家网北京房源信息
- **数据分析**：对房源数据进行清洗、统计和可视化
- **房价预测**随机森林算法进行房价预测
- **地理分析**：在地图上展：使用示房源位置，筛选工作地附近的房源
- **报告生成**：生成详细的分析报告

## 功能模块

### 1. **scraper.py** - 房源爬虫模块
- 爬取链家网北京二手房源信息
- 提取房源标题、价格、面积、位置等信息
- 支持多页爬取
- 数据保存为CSV格式

**使用方法：**
```python
from scraper import LianjiaScaper
scraper = LianjiaScaper(city='bj')
df = scraper.scrape(max_pages=5)
scraper.save_to_csv('houses.csv')
```

### 2. **analysis.py** - 数据分析模块
- 数据清洗和预处理（去除异常值、缺失值）
- 从房源详情中提取房间数、面积等特征
- 计算房屋单价
- 生成数据分布可视化图表

**使用方法：**
```python
from analysis import HouseAnalyzer
analyzer = HouseAnalyzer('houses.csv')
analyzer.clean_data()
analyzer.visualize_price_distribution()
stats = analyzer.get_statistics()
```

### 3. **prediction.py** - 房价预测模块
- 使用随机森林算法进行房价预测
- 模型特征：房间数、房屋面积
- 模型评估：R²分数、RMSE、MAE
- 模型保存和加载

**使用方法：**
```python
from prediction import HousePricePredictor
predictor = HousePricePredictor()
predictor.train(df)
predictor.save_model()
price = predictor.predict(rooms=3, area=120)  # 预测3室120㎡房子的价格
```

### 4. **mapping.py** - 地图可视化模块
- 在交互式地图上标出房源位置
- 按距离工作地的远近用不同颜色标注
- 生成房价热力图
- 筛选工作地附近的房源（支持设定距离范围）

**使用方法：**
```python
from mapping import HouseMapper
mapper = HouseMapper('houses.csv')
mapper.create_map('house_map.html')  # 生成房源位置地图
mapper.create_heatmap('house_heatmap.html')  # 生成热力图
nearby = mapper.get_nearby_houses(max_distance_km=20)  # 获取20km范围内的房源
```

### 5. **main.py** - 主程序
- 整合所有模块
- 执行完整的分析预测工作流
- 自动生成分析报告

**使用方法：**
```bash
python main.py
```

## 安装和使用

### 1. 安装依赖包

```bash
pip install -r requirements.txt
```

### 2. 运行完整实验

```bash
python main.py
```

### 3. 单独运行各模块

```bash
# 爬虫
python scraper.py

# 数据分析
python analysis.py

# 模型预测
python prediction.py

# 地图绘制
python mapping.py
```

## 输出文件说明

| 文件名 | 说明 |
|-------|------|
| `houses.csv` | 爬取的房源原始数据 |
| `price_distribution.png` | 房价、面积等数据分布图 |
| `house_price_model.pkl` | 训练好的预测模型 |
| `house_map.html` | 房源位置地图（用浏览器打开） |
| `house_heatmap.html` | 房价热力图（用浏览器打开） |
| `analysis_report_YYYYMMDD_HHMMSS.txt` | 分析报告 |
| `experiment.log` | 实验执行日志 |

## 工作地点设置

默认工作地点为**北京邮电大学**，坐标：(39.9749, 116.3573)

若要修改工作地点，编辑 `mapping.py` 中的 `WORK_LOCATION` 变量：

```python
WORK_LOCATION = {
    'name': '你的工作地点名称',
    'coord': (纬度, 经度)
}
```

## 配置参数

在 `main.py` 中可以修改以下参数：

```python
experiment = HouseAnalysisExperiment(
    city='bj',      # 城市代码（北京为 bj）
    max_pages=3     # 爬取页数
)
```

## 算法说明

### 房价预测模型：随机森林 (Random Forest)

**模型参数：**
- 决策树数量：100
- 最大深度：15
- 最小分割样本数：5
- 最小叶子节点样本数：2

**预测特征：**
1. 房间数 (房间)
2. 房屋面积 (平方米)

**性能指标：**
- R² Score：模型拟合度 (0-1，越接近1越好)
- RMSE：均方根误差 (万元)
- MAE：平均绝对误差 (万元)

## 数据流程图

```
爬虫模块          数据分析          预测模块          地图模块
┌─────────┐      ┌──────────┐     ┌──────────┐     ┌────────┐
│ 链家网  │──→   │ 数据清洗 │──→  │ 随机森林 │     │ 地图   │
│ 房源    │      │ 特征提取 │     │ 模型训练 │     │ 可视化 │
└─────────┘      │ 可视化   │     └──────────┘     │ 热力图 │
                 └──────────┘           ↓           └────────┘
                      ↓            房价预测              ↓
                  houses.csv    analysis_report    house_map.html
```

## 常见问题

### Q: 爬虫无法连接到链家网怎么办？
A: 
1. 检查网络连接
2. 链家网可能设有爬虫限制，尝试增加延迟时间
3. 可以修改 `scraper.py` 中的 `headers` 来模拟浏览器请求

### Q: 地图显示不正确？
A: 
- 确保有有效的地址或坐标信息
- 可能需要安装 geopy：`pip install geopy`
- 检查网络连接（folium 需要在线获取地图数据）

### Q: 模型预测精度不高？
A: 
1. 增加训练数据（修改 `max_pages` 参数）
2. 添加更多特征（如房屋类型、装修状况等）
3. 调整模型参数
4. 尝试其他算法（XGBoost、神经网络等）

## 技术栈

- **爬虫**：requests、BeautifulSoup4
- **数据处理**：Pandas、NumPy
- **机器学习**：scikit-learn
- **可视化**：Matplotlib、Seaborn、Folium
- **地理信息**：geopy
- **模型持久化**：joblib

## 扩展功能建议

1. **数据持久化**：改用数据库存储替代CSV
2. **Web界面**：使用Flask/Django建立Web应用
3. **更多特征**：添加房屋类型、装修状况、楼层等特征
4. **高级算法**：使用深度学习、梯度提升等算法
5. **实时更新**：定期爬取新数据并更新模型
6. **地理分析**：添加交通、医疗、教育等周边设施分析

## 注意事项

1. **法律合规**：爬虫使用前请确保符合网站的 robots.txt 和服务条款
2. **服务器负担**：不要过于频繁地爬取数据，建议设置合理延迟
3. **隐私保护**：爬取的数据仅供学习和研究使用
4. **数据更新**：房价数据会随时间变化，定期更新数据以保证精度

## 作者

Python房地产数据分析项目

## 许可证

MIT License

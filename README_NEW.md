# 杭州市蓝绿空间生态服务供需评估系统（完整实现版）

**版本：v3.0 - 完整实现版**

基于多源数据和机器学习的城市蓝绿空间生态服务供需评估与智能优化系统。

---

## 🎯 系统特点

- ✅ **16个分析模块**：从数据处理到智能优化的完整链条
- ✅ **9种数据源**：遥感、统计、社会经济数据全面整合
- ✅ **高级算法**：GWR地理加权回归、随机森林机器学习、Huff引力模型
- ✅ **12个专题报告**：详细的分析结果和优化建议

---

## 📦 核心功能

### 1. 供给评估
- 6类生态服务定量评估
- Huff引力模型景观审美评估
- 香农多样性指数
- 2SFCA可达性分析

### 2. 需求评估
- 多维需求框架（人口+环境+社会+POI）
- POI休闲偏好核密度分析
- 环境胁迫加权（热岛+洪涝+污染）
- 经济分层（房价代理）

### 3. 供需匹配
- 完整GWR地理加权回归
- 带宽自动优化（AICc准则）
- Moran's I空间自相关检验
- 基于残差的错配分类

### 4. 智能优化
- 随机森林机器学习模型
- 10个配置特征自动提取
- 特征重要性排序
- 优化策略自动生成

---

## 🚀 快速开始

### 步骤1：安装依赖
```bash
pip install -r requirements.txt
```

### 步骤2：数据准备

将数据放置在 `Data/` 目录：

**必需数据**（核心分析）:
- `杭州市县级区划.shp` - 研究区边界
- `分类2.tif` - 土地利用分类
- `chn_pop_2030_CN_100m_R2025A_v1.tif` - 人口分布
- `杭州市_walk_edges.shp` - 路网
- `杭州市_公服设施.shp` - 公服设施

**扩展数据**（高级分析）:
- `LST2.tif` - 地表温度（气候调节）
- `china.tif` - 数字高程（雨洪管理）
- `PM25全国2024.tif` - PM2.5（空气质量）
- `二手房价.shp` - 房价（经济分析）
- `poi_data.shp` - POI数据（休闲偏好，可选）

### 步骤3：运行分析

**完整分析流程**:
```bash
# 1. 数据预处理（5-10分钟）
python main_super_enhanced.py --preprocess-only

# 2. 完整分析（20-30分钟）
python main_super_enhanced.py --force
```

**高级分析**（可选）:
```bash
# 运行GWR、机器学习等高级模块
python run_advanced_analysis.py
```

---

## 📊 输出成果

### 中间数据 (`1_intermediate_data/`)
- 分析网格、LULC构成
- 供给评分、需求指数
- 可达性、设施影响
- 气候、雨洪、环境、经济分析
- GWR结果、网络优化

### 最终成果 (`2_final_results/`)

**报告** (12个):
1. 分区统计表
2. 分区文字报告
3. 气候调节报告
4. 雨洪管理报告
5. 空气质量报告
6. 经济分析报告
7. 网络优化报告
8. GWR诊断报告
9. 景观审美报告
10. POI分析报告
11. ML优化策略
12. 综合报告

**地图** (5个):
1. 气候调节专题（4合1）
2. 雨洪管理专题（4合1）
3. 环境质量专题（4合1）
4. 经济分析专题（4合1）
5. 综合分析地图（6合1）

---

## 🔧 核心模块

### 数据处理
- `src/data_preprocessing_new.py` - 统一预处理
- `src/lulc_composition_extraction.py` - LULC分析

### 供给评估
- `src/supply_assessment.py` - 生态服务供给
- `src/landscape_aesthetics.py` - 景观审美（Huff模型）
- `src/accessibility_analysis.py` - 可达性分析

### 需求评估
- `src/demand_assessment.py` - 基础需求
- `src/facility_analysis.py` - 设施影响
- `src/poi_analysis.py` - POI休闲偏好

### 环境分析
- `src/climate_regulation.py` - 气候调节（LST）
- `src/stormwater_management.py` - 雨洪管理（DEM）
- `src/environmental_analysis.py` - 空气质量（PM2.5）
- `src/economic_analysis.py` - 经济分析（房价）

### 供需匹配
- `src/mismatch_analysis.py` - 基础错配分析
- `src/gwr_advanced.py` - 高级GWR模型

### 优化策略
- `src/network_optimization.py` - 网络优化
- `src/ml_optimization.py` - 机器学习优化

### 统计报告
- `src/district_statistics.py` - 分区统计



## 💡 使用建议

### 首次运行
```bash
# 完整流程
python main_super_enhanced.py --preprocess-only
python main_super_enhanced.py --force
```

### 后续运行（增量模式）
```bash
# 使用缓存，快速运行
python main_super_enhanced.py
```

### 只更新某个分析
```bash
# 删除对应缓存，重新运行
rm 1_intermediate_data/climate/climate_analysis_new.gpkg
python main_super_enhanced.py
```

---

## 🎓 论文写作支持

### 方法部分
直接引用各模块中的公式和算法：
- GWR模型：`src/gwr_advanced.py`
- Huff模型：`src/landscape_aesthetics.py`
- 随机森林：`src/ml_optimization.py`
- 核密度估计：`src/poi_analysis.py`

### 结果部分
使用12个专题报告的数据和统计

### 图表
5个专题地图（300 DPI），可直接用于论文

---

## ⚙️ 配置说明

主要配置在 `src/config.py`:
- 网格分辨率：100米（可调整）
- 目标坐标系：EPSG:4527
- 数据路径：Data/
- 输出路径：1_intermediate_data/, 2_final_results/

---

## 🐛 常见问题

### Q1: PM2.5数据无效？
A: 运行 `python check_pm25_detailed.py` 诊断

### Q2: 内存不足？
A: 减小网格分辨率或分区域运行

### Q3: 中文显示乱码？
A: 安装SimHei或Microsoft YaHei字体

### Q4: 如何只运行部分分析？
A: 注释掉主程序中不需要的步骤


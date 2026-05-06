# Distributional Inequity in Blue-Green Ecosystem Services | 蓝绿空间生态服务分布不均衡性研究

**English** | [中文](#中文)

---

## Overview

This repository contains the analysis code for the study *"Who benefits from urban greening? Distributional inequity in blue-green ecosystem services from Hangzhou, China"*, submitted to **Humanities and Social Sciences Communications**.

The project develops an integrated framework combining multi-source geospatial data, landscape ecological analysis, geographically weighted regression (GWR), and Random Forest machine learning to assess supply-demand mismatches in blue-green space ecosystem services across eight districts of Hangzhou, China.

## Data Sources

| Data | Source | Resolution | Reference |
|------|--------|-----------|-----------|
| Land Use/Land Cover (LULC) | CLCD — Earth System Science Data | 30 m | Yang & Huang (2021), *Earth Syst. Sci. Data*, 13, 3907–3925 |
| Population Density | WorldPop | 100 m | WorldPop (2018), Global High Resolution Population Denominators |
| Digital Elevation Model (DEM) | NASADEM — NASA EOSDIS LP DAAC | 30 m | NASA JPL (2020), NASADEM_HGT.001 |
| PM₂.₅ Concentration | ChinaHighPM2.5 (CHAP) | 1 km | Wei et al. (2021), *Remote Sens. Environ.*, 252, 112136 |
| Land Surface Temperature (LST) | Landsat-8 thermal bands | 30 m | USGS |
| Housing Prices & POIs | Open-access platforms & OpenStreetMap | — | openstreetmap.org |
| Administrative Boundaries | Standard Map Service, Ministry of Natural Resources | — | — |

## Repository Structure

```
Code/
├── main.py                  # Main analysis pipeline
├── requirements.txt         # Python dependencies
├── .python-version          # Python version (3.12)
├── src/                     # Core analysis modules
│   ├── config.py            # Global configuration
│   ├── lulc_extraction.py   # LULC analysis
│   ├── supply_assessment.py # Ecosystem service supply
│   ├── demand_assessment.py # Multi-dimensional demand
│   ├── accessibility_analysis.py  # Green space accessibility
│   ├── facility_analysis.py       # Public facility analysis
│   ├── poi_analysis.py            # POI recreation preference
│   ├── landscape_aesthetics.py    # Huff model & Shannon diversity
│   ├── climate_regulation.py      # LST & heat island analysis
│   ├── stormwater_management.py   # DEM & flood risk
│   ├── environmental_analysis.py  # PM2.5 air quality
│   ├── economic_analysis.py       # Housing price & environmental justice
│   ├── mismatch_analysis.py       # Supply-demand mismatch
│   ├── gwr_advanced.py            # Geographically weighted regression
│   ├── network_optimization.py    # Ecological network & corridors
│   ├── ml_optimization.py         # Random Forest optimization
│   ├── visualization_utils.py     # Map rendering utilities
│   ├── data_preprocessing_new.py  # Data preprocessing
│   └── district_analysis.py       # District-level statistics
├── Data/                    # Input data (not included in repo)
├── 1_intermediate_data/     # Intermediate analysis results
├── 2_final_results/         # Final outputs (reports & maps)
└── 论文写作/                 # Paper writing files (LaTeX)
```

## Quick Start

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Prepare data

Place the required data files in the `Data/` directory (see Data Sources table above).

### 3. Run analysis

```bash
# Full analysis
python main.py --force

# English labels on figures
python main.py --force --lang en

# Data preprocessing only
python main.py --preprocess-only
```

### Key arguments

| Flag | Description |
|------|-------------|
| `--force` | Force recalculate all steps |
| `--preprocess-only` | Only run data preprocessing |
| `--show-road-labels` | Show road names on maps |
| `--lang cn/en` | Figure language (default: cn) |

## Outputs

- **Reports** (`2_final_results/reports/`): District statistics, climate/stormwater/air quality reports, ML optimization strategies
- **Maps** (`2_final_results/maps/`): Climate regulation, stormwater management, environmental quality, economic analysis, and comprehensive synthesis maps (PDF, 600 DPI)

---

<a id="中文"></a>

## 中文说明

本研究是论文《城市绿化谁受益？杭州蓝绿空间生态服务分布不均衡性研究》（投稿至《Humanities and Social Sciences Communications》）的分析代码。

### 核心功能

- **供给评估**：气候调节、空气净化、雨洪管理、景观审美（Huff模型）、休闲游憩（E2SFCA）、生态连通性（MSPA + IIC）
- **需求评估**：人口密度、热岛强度、PM₂.₅浓度、收入水平（环境正义）、休闲偏好、公服设施
- **供需匹配**：地理加权回归（GWR）、空间自相关检验、错配分类
- **智能优化**：随机森林机器学习、特征重要性排序、优化策略生成

### 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 完整分析流程
python main.py --force

# 生成英文标签图
python main.py --force --lang en
```

### 数据来源

- **土地利用**：中国30m年土地利用数据集 CLCD（Yang & Huang, 2021）
- **人口**：WorldPop 100m网格人口数据
- **DEM**：NASADEM 30m高程数据
- **PM₂.₅**：ChinaHighPM2.5 1km网格数据（Wei et al., 2021）
- **LST**：Landsat-8热红外波段
- **房价与POI**：贝壳找房等开放平台 + OpenStreetMap
- **行政区划**：自然资源部标准地图服务




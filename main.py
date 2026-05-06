"""
超级增强版主流程 - 集成所有新增数据和分析功能

新增功能：
1. 自动数据预处理（裁剪、投影、重采样）
2. DEM地形分析与雨洪管理评估
3. PM2.5空气质量分析
4. 房价经济分析与环境正义评估
5. 多维度综合需求评估
6. 完整的优先级识别体系
"""

import sys
from pathlib import Path

# 添加src到路径
sys.path.insert(0, str(Path(__file__).parent))

import geopandas as gpd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib import rcParams

# 配置中文字体
rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
rcParams['axes.unicode_minus'] = False

# 导入模块
import src.config as config
import src.lulc_extraction as lce
import src.supply_assessment as sa
import src.demand_assessment as da
import src.accessibility_analysis as acc
import src.facility_analysis as fac
import src.mismatch_analysis as ma
import src.district_analysis as dist

# 新增模块
import src.data_preprocessing_new as dpn
import src.climate_regulation as clim
import src.stormwater_management as storm
import src.environmental_analysis as env
import src.economic_analysis as econ
import src.visualization_utils as vis_utils
import src.network_optimization as netopt
import src.landscape_aesthetics as landaes
import src.poi_analysis as poi


def preprocess_new_data_if_needed(force_rerun: bool = False) -> dict:
    """
    预处理新增数据（如果需要）。
    
    Returns
    -------
    dict
        预处理后的文件路径
    """
    print("\n" + "="*60)
    print("检查新增数据预处理状态")
    print("="*60)
    
    # 检查是否已有预处理数据
    processed_files = {
        'population': config.CONFIG.population_processed_path,
        'dem': config.CONFIG.dem_processed_path,
        'pm25': config.CONFIG.pm25_processed_path,
        'house_price': config.CONFIG.house_price_processed_path,
    }
    
    all_exist = all(path.exists() for path in processed_files.values())
    
    if not force_rerun and all_exist:
        print("✓ 预处理数据已存在，跳过预处理")
        return {k: str(v) for k, v in processed_files.items()}
    
    print("开始预处理新增数据...")
    
    # 执行预处理
    results = dpn.preprocess_all_new_data(
        study_area_path=str(config.CONFIG.study_area_path),
        target_crs=config.CONFIG.target_crs,
        target_resolution=config.CONFIG.analysis_grid_resolution,
        output_dir=str(config.CONFIG.processed_dir)
    )
    
    return results


def main(force_rerun: bool = False, preprocess_only: bool = False, show_road_labels: bool = False) -> None:
    """
    运行超级增强版分析流程。
    
    Parameters
    ----------
    force_rerun : bool
        如果为True，强制重新运行所有步骤
    preprocess_only : bool
        如果为True，只执行数据预处理
    """
    print("=" * 60)
    print("杭州市蓝绿空间生态服务供需评估 - 超级增强版")
    print("="  * 60)
    
    if force_rerun:
        print("\n⚠ 强制重新运行模式：将重新计算所有步骤")
    else:
        print("\n✓ 增量运行模式：优先加载已有结果")
    
    config.ensure_directories()
    config.CONFIG.processed_dir.mkdir(parents=True, exist_ok=True)
    
    # ========== 步骤0：数据预处理 ==========
    print("\n[0/12] 预处理新增数据...")
    processed_data = preprocess_new_data_if_needed(force_rerun)
    
    if preprocess_only:
        print("\n✓ 数据预处理完成！")
        print("\n预处理后的数据:")
        for name, path in processed_data.items():
            print(f"  - {name}: {path}")
        return
    
    # ========== 步骤1：初始化 ==========
    print("\n[1/12] 初始化项目目录...")
    
    # ========== 步骤2：加载研究区并生成网格 ==========
    print("\n[2/12] 加载研究区边界并生成分析网格...")
    study_area = gpd.read_file(config.CONFIG.study_area_path)
    study_area = study_area.to_crs(config.CONFIG.target_crs)
    print(f"  ✓ 研究区边界已加载，CRS: {study_area.crs}")
    
    grid_path = config.CONFIG.intermediate_dir / "analysis_grid.gpkg"
    if not force_rerun and grid_path.exists():
        analysis_grid = gpd.read_file(grid_path)
        print(f"  ✓ 从缓存加载分析网格，共 {len(analysis_grid)} 个单元")
    else:
        analysis_grid = lce.generate_analysis_grid(
            study_area, config.CONFIG.analysis_grid_resolution
        )
        analysis_grid.to_file(grid_path, driver="GPKG")
        print(f"  ✓ 分析网格已生成并保存")
    
    # ========== 步骤3：LULC分析 ==========
    print("\n[3/12] 裁剪LULC栅格并计算蓝绿空间构成...")
    lulc_composition_path = config.CONFIG.intermediate_dir / "lulc_composition.gpkg"
    if not force_rerun and lulc_composition_path.exists():
        lulc_composition = gpd.read_file(lulc_composition_path)
        print(f"  ✓ 从缓存加载LULC构成数据")
    else:
        lulc_clipped_path = config.CONFIG.intermediate_dir / "lulc_clipped.tif"
        if not lulc_clipped_path.exists():
            lce.clip_and_reproject_raster(
                config.CONFIG.lulc_raster_path,
                study_area,
                config.CONFIG.target_crs,
                lulc_clipped_path,
            )
        
        lulc_composition = lce.calculate_lulc_composition_per_grid(
            str(lulc_clipped_path), analysis_grid, config.CONFIG.lulc_classes
        )
        lulc_composition.to_file(lulc_composition_path, driver="GPKG")
    
    # [新增] 可视化蓝绿空间分布
    print("  生成蓝绿空间分布图...")
    # 计算蓝绿空间占比
    green_cols = [col for col in lulc_composition.columns if col.startswith('count_')]
    # 假设所有count_开头的列都是蓝绿空间类型（除了可能的total或built_up）
    # 根据config.py，lulc_classes包含所有类型，我们需要筛选出蓝绿类型
    # 这里简化处理：假设除了不透水面(假设代码为7或8，具体看config)外的自然地表都算蓝绿
    # 更安全的方式：直接求和所有count列（如果是纯自然地表分类），或者根据具体列名
    # 这里使用所有count列的总和作为蓝绿空间（临时近似，或者后续修正）
    
    if 'total_pixels' in lulc_composition.columns:
        total = lulc_composition['total_pixels']
    else:
        count_cols = [c for c in lulc_composition.columns if c.startswith('count_')]
        total = lulc_composition[count_cols].sum(axis=1)
    
    # 累计蓝绿空间像素 (排除不透水面，通常ID较大，如 6-10 为建成区)
    # 假设 count_1 (水), count_2 (树), count_4 (草/植被) 是主要的
    bg_cols = [c for c in ['count_1', 'count_2', 'count_3', 'count_4', 'count_5', 'count_11'] if c in lulc_composition.columns]
    if bg_cols:
        bg_sum = lulc_composition[bg_cols].sum(axis=1)
        lulc_composition['blue_green_ratio'] = bg_sum / total.replace(0, 1) * 100
    else:
        lulc_composition['blue_green_ratio'] = 0
    
    comp_dir = config.CONFIG.results_dir / "maps" / "comprehensive"
    comp_dir.mkdir(parents=True, exist_ok=True)
    
    vis_utils.save_individual_subplot(
        lulc_composition, 'blue_green_ratio', '蓝绿空间分布占比',
        comp_dir / '00_蓝绿空间分布.png', cmap='YlGnBu', legend_label='占比 (%)'
    )
    
    # ========== 步骤4：生态服务供给评估 ==========
    print("\n[4/12] 评估生态服务供给...")
    supply_path = config.CONFIG.intermediate_dir / "supply" / "supply_scores.gpkg"
    if not force_rerun and supply_path.exists():
        supply_gdf = gpd.read_file(supply_path)
        print(f"  ✓ 从缓存加载供给数据")
    else:
        supply_gdf = sa.calculate_regulation_services(lulc_composition, None)
        supply_path.parent.mkdir(parents=True, exist_ok=True)
        supply_gdf.to_file(supply_path, driver="GPKG")
    
    # ========== 步骤5：景观多样性与网络连通性分析 ==========
    print("\n[5/12] 分析景观多样性与网络连通性...")
    landscape_path = config.CONFIG.intermediate_dir / "landscape" / "landscape_network.gpkg"
    if not force_rerun and landscape_path.exists():
        supply_enhanced = gpd.read_file(landscape_path)
        print(f"  ✓ 从缓存加载景观网络数据")
    else:
        # 合并LULC数据
        supply_with_lulc = supply_gdf.copy()
        lulc_cols = [col for col in lulc_composition.columns if col.startswith('count_')]
        for col in lulc_cols:
            if col not in supply_with_lulc.columns:
                supply_with_lulc[col] = lulc_composition[col]
        
        # 1. 计算香农多样性指数
        print("  [1/5] 计算香农多样性指数...")
        supply_with_diversity = landaes.calculate_shannon_diversity(supply_with_lulc)
        
        # 2. 计算斑块重要性
        print("  [2/5] 计算斑块重要性...")
        supply_importance = netopt.calculate_patch_importance(supply_with_diversity)
        
        # 3. 识别生态廊道 (MSPA核心逻辑之一)
        print("  [3/5] 识别生态廊道...")
        supply_corridor = netopt.identify_ecological_corridors(supply_importance)
        
        # 4. 计算网络连通性指数
        print("  [4/5] 计算网络连通性指数...")
        supply_connectivity = netopt.calculate_connectivity_index(supply_corridor, search_radius=1000.0)
        
        # 5. 识别踏脚石 (MSPA核心逻辑之二：孤岛/桥接点)
        print("  [5/5] 识别踏脚石与关键节点...")
        supply_enhanced = netopt.identify_stepping_stones(supply_connectivity, max_gap=500.0)
        
        landscape_path.parent.mkdir(parents=True, exist_ok=True)
        supply_enhanced.to_file(landscape_path, driver="GPKG")
        
    # [新增] 可视化景观网络分析结果
    print("  生成景观网络分析图...")
    vis_dir = config.CONFIG.results_dir / "maps" / "landscape"
    vis_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. 香农多样性
    if 'shannon_diversity' in supply_enhanced.columns:
        vis_utils.save_individual_subplot(
            supply_enhanced, 'shannon_diversity', '景观多样性指数 (Shannon)',
            vis_dir / '05_景观多样性.png', cmap='YlGnBu', legend_label='多样性指数'
        )
    
    # 2. 网络连通性
    if 'connectivity_index' in supply_enhanced.columns:
        vis_utils.save_individual_subplot(
            supply_enhanced, 'connectivity_index', '网络连通性指数',
            vis_dir / '06_网络连通性.png', cmap='RdYlGn', legend_label='连通性指数'
        )
        
    # 3. 生态网络结构 (廊道 + 踏脚石 + 核心斑块)
    # 这是一个分类数据，我们需要构造一个数值字段或者分类绘图
    # 这里构造一个分类代码字段用于绘图
    print("  绘制生态网络结构图...")
    supply_enhanced['network_type_code'] = 0
    
    if 'importance_class' in supply_enhanced.columns:
        # 核心斑块 (Code 3)
        supply_enhanced.loc[supply_enhanced['importance_class'].isin(['高重要性', '较高重要性']), 'network_type_code'] = 3
    
    if 'is_corridor' in supply_enhanced.columns:
        # 廊道 (Code 2)
        supply_enhanced.loc[supply_enhanced['is_corridor'] == True, 'network_type_code'] = 2
        
    if 'is_stepping_stone' in supply_enhanced.columns:
        # 踏脚石 (Code 1)
        supply_enhanced.loc[supply_enhanced['is_stepping_stone'] == True, 'network_type_code'] = 1
        
    # 自定义colormap: 0:背景(浅灰), 1:踏脚石(橙), 2:廊道(绿), 3:核心(深绿)
    from matplotlib.colors import ListedColormap
    network_colors = ListedColormap(['#f0f0f0', '#f39c12', '#2ecc71', '#27ae60'])
    
    # 仅绘制有意义的区域
    network_mask = supply_enhanced['network_type_code'] > 0
    if network_mask.any():
        subset = supply_enhanced[network_mask].copy()
        # 保存图表
        try:
            fig, ax = plt.subplots(figsize=(10, 10))
            subset.plot(column='network_type_code', cmap=network_colors, categorical=True, legend=True, ax=ax)
            ax.set_title('生态网络结构 (核心斑块-廊道-踏脚石)', fontsize=14)
            ax.axis('off')
            vis_utils.add_map_elements(ax)
            
            # 自定义图例
            import matplotlib.patches as mpatches
            patches = [
                mpatches.Patch(color='#27ae60', label='核心斑块 (Core)'),
                mpatches.Patch(color='#2ecc71', label='生态廊道 (Corridor)'),
                mpatches.Patch(color='#f39c12', label='踏脚石 (Stepping Stone)')
            ]
            ax.legend(handles=patches, loc='lower right')
            
            plt.tight_layout()
            plt.savefig(vis_dir / '07_生态网络结构.png', dpi=300)
            plt.close()
            print(f"  ✓ 生态网络结构图已保存")
        except Exception as e:
            print(f"  ⚠ 绘制生态网络图失败: {e}")
    
    # ========== 步骤6：绿地可达性分析 ==========
    print("\n[6/12] 分析绿地可达性...")
    accessibility_path = config.CONFIG.intermediate_dir / "accessibility" / "accessibility.gpkg"
    if not force_rerun and accessibility_path.exists():
        supply_with_access = gpd.read_file(accessibility_path)
        print(f"  ✓ 从缓存加载可达性数据")
    else:
        green_spaces = acc.extract_green_spaces(lulc_composition, green_threshold=10)
        
        try:
            road_network = gpd.read_file(config.CONFIG.road_network_path)
            print(f"  ✓ 路网数据已加载: {len(road_network)} 条路段")
            supply_with_access = acc.calculate_network_accessibility(
                supply_enhanced, green_spaces, road_network, max_distance=800.0
            )
            supply_with_access["accessibility_score"] = supply_with_access["network_accessibility_score"]
        except Exception as e:
            print(f"  ⚠ 路网数据加载失败: {e}")
            supply_with_access = acc.calculate_euclidean_accessibility(
                supply_enhanced, green_spaces, max_distance=800.0
            )
        
        accessibility_path.parent.mkdir(parents=True, exist_ok=True)
        supply_with_access.to_file(accessibility_path, driver="GPKG")
    
    # ========== 步骤6.5：文化服务供给评估（Huff模型 + 2SFCA）==========
    print("\n[6.5/13] 评估文化服务供给（景观审美 + 休闲游憩）...")
    cultural_supply_path = config.CONFIG.intermediate_dir / "supply" / "cultural_services.gpkg"
    if not force_rerun and cultural_supply_path.exists():
        supply_with_cultural = gpd.read_file(cultural_supply_path)
        print(f"  ✓ 从缓存加载文化服务数据")
    else:
        # 提取绿地斑块（用于Huff模型和2SFCA）
        green_spaces = acc.extract_green_spaces(lulc_composition, green_threshold=10)
        
        # 合并多样性和连通性指标到绿地斑块
        if 'shannon_diversity' in supply_enhanced.columns:
            # 为绿地斑块添加多样性指标
            green_with_diversity = green_spaces.copy()
            # 简化：使用绿地中心点匹配最近网格的多样性值
            from scipy.spatial import cKDTree
            green_coords = np.array([[g.centroid.x, g.centroid.y] for g in green_spaces.geometry])
            grid_coords = np.array([[g.centroid.x, g.centroid.y] for g in supply_enhanced.geometry])
            tree = cKDTree(grid_coords)
            _, indices = tree.query(green_coords, k=1)
            green_with_diversity['shannon_diversity'] = supply_enhanced.iloc[indices]['shannon_diversity'].values
        else:
            green_with_diversity = green_spaces
        
        # 1. Huff引力模型：景观审美供给
        print("  [文化服务1/2] Huff引力模型（景观审美）...")
        supply_with_aesthetic = sa.calculate_huff_model(
            supply_with_access, 
            green_with_diversity,
            decay_parameter=2.0
        )
        
        # 2. 2SFCA方法：休闲游憩可达性
        print("  [文化服务2/2] 2SFCA方法（休闲游憩）...")
        # 需要人口数据，先加载
        if 'population' in processed_data:
            pop_field = 'population_sum'
            # 临时聚合人口到当前网格
            temp_pop_gdf = da.aggregate_population_to_grid(
                processed_data['population'], supply_with_aesthetic
            )
            supply_with_aesthetic['population_sum'] = temp_pop_gdf['population_sum']
        else:
            # 使用默认人口
            supply_with_aesthetic['population_sum'] = 100.0
            pop_field = 'population_sum'
        
        supply_with_cultural = sa.calculate_2sfca(
            supply_with_aesthetic,
            green_with_diversity,
            search_radius=1000.0,
            demand_field=pop_field
        )
        
        # 综合文化服务供给指数
        cultural_weights = {'aesthetic': 0.5, 'recreation': 0.5}
        supply_with_cultural['cultural_service_supply'] = (
            cultural_weights['aesthetic'] * supply_with_cultural.get('aesthetic_supply_norm', 0) +
            cultural_weights['recreation'] * supply_with_cultural.get('recreation_accessibility_norm', 0)
        )
        
        print(f"  ✓ 文化服务供给评估完成")
        print(f"    - 景观审美权重: {cultural_weights['aesthetic']}")
        print(f"    - 休闲游憩权重: {cultural_weights['recreation']}")
        
        cultural_supply_path.parent.mkdir(parents=True, exist_ok=True)
        supply_with_cultural.to_file(cultural_supply_path, driver="GPKG")
    
    # ========== 步骤7：人口需求基础数据 ==========
    print("\n[7/14] 聚合人口数据到网格...")
    demand_base_path = config.CONFIG.intermediate_dir / "demand" / "population_grid.gpkg"
    if not force_rerun and demand_base_path.exists():
        demand_base_gdf = gpd.read_file(demand_base_path)
        print(f"  ✓ 从缓存加载多维需求基础数据")
    else:
        # 1. 人口维度：静态人口数据
        if 'population' in processed_data:
            population_gdf = da.aggregate_population_to_grid(
                processed_data['population'], analysis_grid
            )
        else:
            print(f"  ⚠ 使用原始人口数据")
            pop_clipped_path = config.CONFIG.intermediate_dir / "population_clipped.tif"
            if not pop_clipped_path.exists():
                lce.clip_and_reproject_raster(
                    config.CONFIG.population_raster_path,
                    study_area,
                    config.CONFIG.target_crs,
                    pop_clipped_path,
                )
            population_gdf = da.aggregate_population_to_grid(
                str(pop_clipped_path), analysis_grid
            )
        
        # 标准化人口密度 (0-1)
        pop_values = population_gdf['population_sum'].values
        if pop_values.max() > 0:
            population_gdf['population_demand_norm'] = pop_values / pop_values.max()
        else:
            population_gdf['population_demand_norm'] = 0
        
        print(f"    ✓ 人口需求: 最大 {pop_values.max():.0f}人, 平均 {pop_values.mean():.0f}人")
        
        demand_base_gdf = population_gdf.copy()
        demand_base_path.parent.mkdir(parents=True, exist_ok=True)
        demand_base_gdf.to_file(demand_base_path, driver="GPKG")
    
    # ========== 步骤8：LST气候调节分析 ==========
    print("\n[8/14] 分析地表温度与热岛效应...")
    climate_path = config.CONFIG.intermediate_dir / "climate" / "climate_analysis_new.gpkg"
    if not force_rerun and climate_path.exists():
        climate_gdf = gpd.read_file(climate_path)
        print(f"  ✓ 从缓存加载气候分析数据")
    else:
        if config.CONFIG.lst_raster_path.exists():
            # 合并LULC数据以计算绿地覆盖率
            grid_with_lulc = demand_base_gdf.copy()
            lulc_cols = [col for col in lulc_composition.columns if col.startswith('count_')]
            for col in lulc_cols:
                if col not in grid_with_lulc.columns:
                    grid_with_lulc[col] = lulc_composition[col]
            
            grid_with_lst = clim.aggregate_lst_to_grid(
                str(config.CONFIG.lst_raster_path), grid_with_lulc
            )
            grid_with_lst = clim.classify_heat_island_intensity(grid_with_lst)
            grid_with_lst = clim.calculate_cooling_effect(grid_with_lst)
            grid_with_lst = clim.identify_priority_cooling_areas(grid_with_lst)
            
            # 标准化热岛强度为需求指数
            heat_map = {'冷岛': 0, '弱冷岛': 0.2, '正常': 0.4, '弱热岛': 0.6, '中热岛': 0.8, '强热岛': 1.0}
            grid_with_lst['heat_demand_norm'] = grid_with_lst['heat_island_intensity'].map(heat_map).fillna(0.4)
            
            climate_gdf = grid_with_lst
            climate_path.parent.mkdir(parents=True, exist_ok=True)
            climate_gdf.to_file(climate_path, driver="GPKG")
            print(f"  ✓ 热岛需求已标准化")
        else:
            print(f"  ⚠ LST数据文件不存在，跳过气候分析")
            climate_gdf = demand_base_gdf.copy()
            climate_gdf['heat_demand_norm'] = 0.4  # 默认中等需求
    
    # ========== 步骤9：DEM地形与雨洪管理分析（新增）==========
    print("\n[9/14] 分析地形与雨洪管理...")
    stormwater_path = config.CONFIG.intermediate_dir / "stormwater" / "stormwater_analysis.gpkg"
    if not force_rerun and stormwater_path.exists():
        stormwater_gdf = gpd.read_file(stormwater_path)
        print(f"  ✓ 从缓存加载雨洪分析数据")
    else:
        if 'dem' in processed_data and Path(processed_data['dem']).exists():
            # 合并LULC数据以计算绿地效益
            grid_with_lulc = demand_base_gdf.copy()
            lulc_cols = [col for col in lulc_composition.columns if col.startswith('count_')]
            for col in lulc_cols:
                if col not in grid_with_lulc.columns:
                    grid_with_lulc[col] = lulc_composition[col]
            
            grid_with_dem = storm.aggregate_dem_to_grid(
                processed_data['dem'], grid_with_lulc
            )
            grid_with_dem = storm.calculate_terrain_indices(grid_with_dem)
            grid_with_dem = storm.classify_terrain_type(grid_with_dem)
            grid_with_dem = storm.estimate_runoff_potential(grid_with_dem, rainfall=100.0)
            grid_with_dem = storm.calculate_green_infrastructure_benefit(grid_with_dem)
            grid_with_dem = storm.identify_priority_flood_areas(grid_with_dem)
            
            stormwater_gdf = grid_with_dem
            stormwater_path.parent.mkdir(parents=True, exist_ok=True)
            stormwater_gdf.to_file(stormwater_path, driver="GPKG")
            
            # 生成雨洪管理报告
            storm_report_path = config.CONFIG.results_dir / "reports" / "stormwater_report.csv"
            storm_report_path.parent.mkdir(parents=True, exist_ok=True)
            storm.generate_stormwater_report(stormwater_gdf, str(storm_report_path))
        else:
            print(f"  ⚠ DEM数据不存在，跳过雨洪分析")
            stormwater_gdf = demand_base_gdf.copy()
    
    # ========== 步骤10：PM2.5环境质量分析（新增）==========
    print("\n[10/14] 分析PM2.5与空气质量...")
    env_path = config.CONFIG.intermediate_dir / "environment" / "env_analysis.gpkg"
    if not force_rerun and env_path.exists():
        env_gdf = gpd.read_file(env_path)
        print(f"  ✓ 从缓存加载环境分析数据")
    else:
        if 'pm25' in processed_data and Path(processed_data['pm25']).exists():
            grid_with_pm25 = env.aggregate_pm25_to_grid(
                processed_data['pm25'], demand_base_gdf
            )
            
            # 应用空气质量分类（使用classify_air_quality函数）
            grid_with_pm25['air_quality'] = grid_with_pm25['pm25_mean'].apply(env.classify_air_quality)
            
            # 计算PM2.5减少量（使用estimate_air_purification_benefit）
            grid_with_pm25 = env.estimate_air_purification_benefit(grid_with_pm25)
            
            # 识别污染优先区域（需要供给数据，暂时跳过，后续在错配分析后添加）
            
            # 标准化PM2.5为需求指数（污染越高需求越大）
            pm25_values = grid_with_pm25['pm25_mean'].values
            if pm25_values.max() > 0:
                grid_with_pm25['pollution_demand_norm'] = pm25_values / pm25_values.max()
            else:
                grid_with_pm25['pollution_demand_norm'] = 0
            
            env_gdf = grid_with_pm25
            env_path.parent.mkdir(parents=True, exist_ok=True)
            env_gdf.to_file(env_path, driver="GPKG")
            print(f"  ✓ PM2.5需求已标准化")
        else:
            print(f"  ⚠ PM2.5数据不存在或无效，跳过环境分析")
            env_gdf = demand_base_gdf.copy()
            env_gdf['pollution_demand_norm'] = 0
    
    # ========== 步骤11：房价经济与环境正义分析（新增）==========
    print("\n[11/14] 分析房价与环境正义...")
    econ_path = config.CONFIG.intermediate_dir / "economic" / "econ_analysis.gpkg"
    if not force_rerun and econ_path.exists():
        econ_gdf = gpd.read_file(econ_path)
        print(f"  ✓ 从缓存加载经济分析数据")
    else:
        if 'house_price' in processed_data and Path(processed_data['house_price']).exists():
            grid_with_price = econ.aggregate_house_price_to_grid(
                processed_data['house_price'], demand_base_gdf
            )
            grid_with_price = econ.classify_income_level(grid_with_price)
            # 识别环境正义优先区域（需要供给数据，暂时跳过，后续在错配分析后添加）
            
            # 收入需求权重：低收入区需求更高（环境正义）
            income_map = {'低收入区': 1.0, '中低收入区': 0.7, '中高收入区': 0.4, '高收入区': 0.2}
            grid_with_price['income_demand_norm'] = grid_with_price['income_level'].map(income_map).fillna(0.5)
            
            econ_gdf = grid_with_price
            econ_path.parent.mkdir(parents=True, exist_ok=True)
            econ_gdf.to_file(econ_path, driver="GPKG")
            print(f"  ✓ 收入需求已标准化")
        else:
            print(f"  ⚠ 房价数据不存在，跳过经济分析")
            econ_gdf = demand_base_gdf.copy()
            econ_gdf['income_demand_norm'] = 0.5  # 默认中等需求
    
    # ========== 步骤12：多维需求量化框架整合 ==========
    print("\n[12/14] 整合多维需求量化框架...")
    multidim_demand_path = config.CONFIG.intermediate_dir / "demand" / "demand_multidim_integrated.gpkg"
    if not force_rerun and multidim_demand_path.exists():
        demand_enhanced_gdf = gpd.read_file(multidim_demand_path)
        print(f"  ✓ 从缓存加载多维需求数据")
    else:
        # 整合所有维度数据
        print("  整合5个维度的需求指标...")
        demand_multidim = demand_base_gdf.copy()
        
        # 合并各维度的标准化需求指数和原始专题字段
        # 1. 人口需求（已在demand_base_gdf中）
        
        # 2. 热岛需求 + 气候专题字段
        climate_fields = ['heat_demand_norm', 'lst_mean', 'heat_island_intensity', 'green_coverage', 'cooling_priority']
        for field in climate_fields:
            if field in climate_gdf.columns:
                demand_multidim[field] = climate_gdf[field]
        if 'heat_demand_norm' not in demand_multidim.columns:
            demand_multidim['heat_demand_norm'] = 0.4
        
        # 3. PM2.5污染需求 + 环境专题字段
        env_fields = ['pollution_demand_norm', 'pm25_mean', 'air_quality', 'pm25_reduction', 'pollution_priority']
        for field in env_fields:
            if field in env_gdf.columns:
                demand_multidim[field] = env_gdf[field]
        if 'pollution_demand_norm' not in demand_multidim.columns:
            demand_multidim['pollution_demand_norm'] = 0
        
        # 4. 收入需求 + 经济专题字段
        econ_fields = ['income_demand_norm', 'price_mean', 'income_level', 'equity_priority']
        for field in econ_fields:
            if field in econ_gdf.columns:
                demand_multidim[field] = econ_gdf[field]
        if 'income_demand_norm' not in demand_multidim.columns:
            demand_multidim['income_demand_norm'] = 0.5
        
        # 5. 雨洪管理专题字段
        storm_fields = ['elevation_mean', 'terrain_type', 'flood_risk_score', 'flood_priority']
        for field in storm_fields:
            if field in stormwater_gdf.columns:
                demand_multidim[field] = stormwater_gdf[field]
        
        # 5. POI偏好需求
        print("  计算POI休闲偏好...")
        try:
            facilities_gdf = gpd.read_file(config.CONFIG.facilities_path)
            # 注意：calculate_recreation_preference的参数顺序是(poi_gdf, grid_gdf)
            demand_with_poi = poi.calculate_recreation_preference(
                facilities_gdf, demand_multidim, bandwidth=500
            )
            if 'recreation_preference' in demand_with_poi.columns:
                pref_values = demand_with_poi['recreation_preference'].values
                if pref_values.max() > 0:
                    demand_with_poi['preference_demand_norm'] = pref_values / pref_values.max()
                else:
                    demand_with_poi['preference_demand_norm'] = 0
                demand_multidim = demand_with_poi  # 更新demand_multidim
                print(f"    ✓ POI偏好: 范围 {pref_values.min():.3f}-{pref_values.max():.3f}")
            else:
                demand_multidim['preference_demand_norm'] = 0
        except Exception as e:
            print(f"    ⚠ POI处理失败: {e}")
            demand_multidim['preference_demand_norm'] = 0
        
        # 6. 公服设施需求
        print("  计算公服设施需求...")
        try:
            facilities_gdf = gpd.read_file(config.CONFIG.facilities_path)
            demand_with_facility = fac.calculate_facility_density(
                demand_multidim, facilities_gdf, buffer_distance=500.0
            )
            
            if 'SeviceDeta' in facilities_gdf.columns:
                facility_type_field = 'SeviceDeta'
            elif 'PubSevice' in facilities_gdf.columns:
                facility_type_field = 'PubSevice'
            else:
                facility_type_field = None
            
            if facility_type_field:
                demand_with_facility = fac.calculate_facility_weighted_demand(
                    demand_with_facility, facilities_gdf, facility_type_field
                )
            
            if 'facility_weighted_demand' in demand_with_facility.columns:
                fac_values = demand_with_facility['facility_weighted_demand'].values
                if fac_values.max() > 0:
                    demand_with_facility['facility_demand_norm'] = fac_values / fac_values.max()
                else:
                    demand_with_facility['facility_demand_norm'] = 0
            else:
                demand_with_facility['facility_demand_norm'] = 0
            
            demand_multidim = demand_with_facility  # 更新demand_multidim
            print(f"    ✓ 设施需求计算完成")
        except Exception as e:
            print(f"    ⚠ 设施处理失败: {e}")
            demand_multidim['facility_demand_norm'] = 0
        
        # 7. AHP权重加权整合
        print("  [AHP权重叠加] 生成综合需求指数...")
        weights = {
            'population': 0.20,    # 人口需求
            'heat': 0.15,          # 热岛需求
            'pollution': 0.15,     # 污染需求
            'income': 0.15,        # 收入需求（环境正义）
            'preference': 0.15,    # 居民偏好
            'facility': 0.20,      # 公服设施
        }
        
        demand_multidim['comprehensive_demand'] = (
            weights['population'] * demand_multidim.get('population_demand_norm', 0) +
            weights['heat'] * demand_multidim.get('heat_demand_norm', 0.4) +
            weights['pollution'] * demand_multidim.get('pollution_demand_norm', 0) +
            weights['income'] * demand_multidim.get('income_demand_norm', 0.5) +
            weights['preference'] * demand_multidim.get('preference_demand_norm', 0) +
            weights['facility'] * demand_multidim.get('facility_demand_norm', 0)
        )
        
        # 标准化到0-1
        demand_values = demand_multidim['comprehensive_demand'].values
        if demand_values.max() > 0:
            demand_multidim['comprehensive_demand'] = demand_values / demand_values.max()
        
        print(f"    ✓ 综合需求指数: {demand_values.min():.3f} ~ {demand_values.max():.3f}")
        print(f"    ✓ AHP权重: 人口{weights['population']}, 热岛{weights['heat']}, "
              f"污染{weights['pollution']}, 收入{weights['income']}, "
              f"偏好{weights['preference']}, 设施{weights['facility']}")
        
        demand_enhanced_gdf = demand_multidim
        multidim_demand_path.parent.mkdir(parents=True, exist_ok=True)
        demand_enhanced_gdf.to_file(multidim_demand_path, driver="GPKG")
    
    # ========== 步骤13：供需错配分析 ==========
    print("\n[13/14] 分析供需错配...")
    mismatch_path = config.CONFIG.intermediate_dir / "mismatch" / "mismatch_super.gpkg"
    if not force_rerun and mismatch_path.exists():
        mismatch_classified = gpd.read_file(mismatch_path)
        print(f"  ✓ 从缓存加载错配数据")
    else:
        # 先从demand_enhanced_gdf中提取comprehensive_demand作为demand_index
        demand_for_gwr = demand_enhanced_gdf.copy()
        if 'comprehensive_demand' in demand_for_gwr.columns:
            demand_for_gwr['demand_index'] = demand_for_gwr['comprehensive_demand']
        else:
            demand_for_gwr['demand_index'] = 0.0
        
        # 使用包含文化服务的供给数据
        mismatch_gdf = ma.run_gwr(supply_with_cultural, demand_for_gwr, [])
        
        # 确保demand_index被正确设置
        if "comprehensive_demand" in demand_enhanced_gdf.columns:
            mismatch_gdf["demand_index"] = demand_enhanced_gdf["comprehensive_demand"].values
        
        # 供给指数已经由run_gwr计算，但如果有adjusted_supply_index则使用它
        if "adjusted_supply_index" in mismatch_gdf.columns:
            mismatch_gdf["supply_index"] = mismatch_gdf["adjusted_supply_index"]
        
        # 重新计算错配gap
        demand_vals = np.array(mismatch_gdf["demand_index"].values, dtype=float)
        supply_vals = np.array(mismatch_gdf["supply_index"].values, dtype=float)
        mismatch_gdf["mismatch_gap"] = np.nan_to_num(demand_vals - supply_vals, nan=0.0)
        
        # 保留所有原始字段用于专题地图绘制
        # 从demand_enhanced_gdf合并气候、雨洪、环境、经济等字段
        fields_to_keep = [
            # 气候相关
            'lst_mean', 'heat_island_intensity', 'green_coverage', 'cooling_priority',
            # 雨洪相关
            'elevation_mean', 'terrain_type', 'flood_risk_score', 'flood_priority',
            # 环境相关
            'pm25_mean', 'air_quality', 'pm25_reduction', 'pollution_priority',
            # 经济相关
            'price_mean', 'income_level', 'equity_priority'
        ]
        
        for field in fields_to_keep:
            if field in demand_enhanced_gdf.columns:
                mismatch_gdf[field] = demand_enhanced_gdf[field].values
        
        # 计算优先干预区域（需要供需数据）
        print("  计算优先干预区域...")
        # 污染优先区域：高PM2.5 + 低供给
        if 'pm25_mean' in mismatch_gdf.columns:
            pm25_threshold = mismatch_gdf['pm25_mean'].quantile(0.75)  # 前25%高污染
            supply_threshold = mismatch_gdf['supply_index'].quantile(0.25)  # 后25%低供给
            mismatch_gdf['pollution_priority'] = (
                (mismatch_gdf['pm25_mean'] > pm25_threshold) & 
                (mismatch_gdf['supply_index'] < supply_threshold)
            )
            print(f"    ✓ 污染优先区域: {mismatch_gdf['pollution_priority'].sum()} 个网格")
        
        # 环境正义优先区域：低收入 + 低供给
        if 'income_level' in mismatch_gdf.columns:
            low_income = mismatch_gdf['income_level'].isin(['低收入区', '中低收入区'])
            supply_threshold = mismatch_gdf['supply_index'].quantile(0.25)
            mismatch_gdf['equity_priority'] = (
                low_income & 
                (mismatch_gdf['supply_index'] < supply_threshold)
            )
            print(f"    ✓ 环境正义优先区域: {mismatch_gdf['equity_priority'].sum()} 个网格")
        
        # 洪涝优先区域：使用百分位数而不是固定阈值
        if 'flood_risk_score' in mismatch_gdf.columns:
            flood_threshold = mismatch_gdf['flood_risk_score'].quantile(0.90)  # 前10%高风险
            mismatch_gdf['flood_priority'] = mismatch_gdf['flood_risk_score'] > flood_threshold
            print(f"    ✓ 洪涝优先区域: {mismatch_gdf['flood_priority'].sum()} 个网格 (前10%高风险)")
        
        mismatch_classified = ma.analyze_gwr_residuals(mismatch_gdf, mismatch_gdf)
        mismatch_path.parent.mkdir(parents=True, exist_ok=True)
        mismatch_classified.to_file(mismatch_path, driver="GPKG")
    
    # ========== 分区统计 ==========
    print("\n生成分区统计...")
    district_stats = dist.calculate_district_statistics(
        mismatch_classified, study_area, district_name_field="县"
    )
    
    stats_path = config.CONFIG.results_dir / "reports" / "district_statistics_super.csv"
    stats_path.parent.mkdir(parents=True, exist_ok=True)
    district_stats.to_csv(stats_path, index=False, encoding='utf-8-sig')
    print(f"  ✓ 分区统计表已保存至 {stats_path}")
    
    report_path = config.CONFIG.results_dir / "reports" / "district_report_super.txt"
    dist.generate_district_report(district_stats, str(report_path))
    print(f"  ✓ 分区报告已保存至 {report_path}")
    
    # ========== 可视化 ==========
    print("\n生成超级增强版可视化地图...")
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib import rcParams
    
    # 设置中文字体
    vis_utils.setup_chinese_font()
    
    # 加载路网数据作为底图
    road_path = Path('Data/杭州市_walk_edges.shp')
    roads_gdf = None
    if road_path.exists():
        print("  加载路网底图...")
        try:
            roads_gdf = vis_utils.load_road_network(
                road_path, 
                study_area=study_area,
                target_crs=str(study_area.crs)
            )
            roads_gdf = vis_utils.classify_road_hierarchy(roads_gdf)
            print(f"    ✓ 路网加载成功，共 {len(roads_gdf)} 条道路")
        except Exception as e:
            print(f"    ⚠ 路网加载失败: {e}")
            roads_gdf = None
    
    # 辅助函数：添加路网底图到子图
    def add_basemap_to_ax(ax):
        """在子图上添加路网底图"""
        if roads_gdf is not None:
            vis_utils.add_road_basemap(
                ax, roads_gdf, 
                show_labels=show_road_labels, 
                label_major_only=True,
                road_color='#d3d3d3',
                road_linewidth=0.3
            )
    
    # 辅助函数：添加县名标注
    def add_district_labels(ax, districts_gdf, name_field='县'):
        """在地图上添加县界和县名标注"""
        if districts_gdf is None or len(districts_gdf) == 0:
            return
        
        # 绘制县界
        districts_gdf.boundary.plot(ax=ax, color='black', linewidth=1.5, linestyle='--', alpha=0.6)
        
        # 添加县名标注
        for idx, row in districts_gdf.iterrows():
            # 获取几何中心点
            centroid = row.geometry.centroid
            district_name = row.get(name_field, '')
            
            if district_name:
                # 添加文字标注（带白色背景）
                ax.text(
                    centroid.x, centroid.y, district_name,
                    fontsize=11, fontweight='bold',
                    ha='center', va='center',
                    bbox=dict(boxstyle='round,pad=0.5', facecolor='white', 
                             edgecolor='black', alpha=0.8, linewidth=1.5),
                    zorder=1000  # 确保标注在最上层
                )
    
    # 辅助函数：添加指北针和比例尺
    add_map_elements = vis_utils.add_map_elements

    # 辅助函数：保存单独的子图
    def save_individual_subplot(data_gdf, column, title, output_path, 
                                cmap=None, colors_dict=None, 
                                legend_label=None, vmin=None, vmax=None,
                                figsize=(12, 10)):
        """
        保存单独的高清子图
        
        Parameters:
        - data_gdf: 数据GeoDataFrame
        - column: 要绘制的列名（如果是分类图则为None）
        - title: 图标题
        - output_path: 输出路径
        - cmap: colormap（用于连续值）
        - colors_dict: 颜色字典（用于分类值）
        - legend_label: 图例标签
        - vmin, vmax: 值域范围
        - figsize: 图大小
        """
        fig, ax = plt.subplots(1, 1, figsize=figsize)
        add_basemap_to_ax(ax)
        
        if colors_dict:
            # 分类图
            legend_handles = []
            for category, color in colors_dict.items():
                subset = data_gdf[data_gdf[column] == category]
                if len(subset) > 0:
                    subset.plot(ax=ax, color=color, alpha=0.7, edgecolor='none')
                    # 手动创建图例项
                    from matplotlib.patches import Patch
                    legend_handles.append(Patch(facecolor=color, edgecolor='black', label=category, alpha=0.7))
            
            # 只有当有图例项时才显示图例
            if legend_handles:
                ax.legend(handles=legend_handles, loc='best', fontsize=12, framealpha=0.9, 
                         edgecolor='black', fancybox=True)
        elif column:
            # 连续值图
            plot_kwargs = {
                'column': column,
                'cmap': cmap,
                'legend': True,
                'ax': ax,
                'alpha': 0.7,
                'edgecolor': 'none'
            }
            if legend_label:
                plot_kwargs['legend_kwds'] = {'label': legend_label, 'shrink': 0.8}
            if vmin is not None:
                plot_kwargs['vmin'] = vmin
            if vmax is not None:
                plot_kwargs['vmax'] = vmax
            
            data_gdf.plot(**plot_kwargs)
        
        study_area.boundary.plot(ax=ax, color='black', linewidth=2)
        add_district_labels(ax, study_area); add_map_elements(ax)  # 添加县名标注
        ax.set_title(title, fontsize=16, fontweight='bold', pad=20)
        ax.axis('off')
        
        plt.tight_layout()
        output_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
    
    # 地图集合
    maps_generated = []
    
    # 1. 气候调节专题（如果有LST）
    if "lst_mean" in mismatch_classified.columns and "heat_island_intensity" in mismatch_classified.columns:
        print("  生成气候调节专题地图...")
        fig, axes = plt.subplots(2, 2, figsize=(20, 16))
        fig.suptitle('气候调节与热岛效应分析', fontsize=20, fontweight='bold')
        
        # 子图1: 地表温度分布
        ax1 = axes[0, 0]
        add_basemap_to_ax(ax1)
        valid_lst = mismatch_classified[mismatch_classified['lst_mean'] > 0]
        valid_lst.plot(column='lst_mean', cmap='RdYlBu_r', legend=True, ax=ax1,
                      legend_kwds={'label': '地表温度 (°C)', 'shrink': 0.8}, alpha=0.7)
        study_area.boundary.plot(ax=ax1, color='black', linewidth=2)
        add_district_labels(ax1, study_area); add_map_elements(ax1)
        ax1.set_title('地表温度分布', fontsize=14, fontweight='bold')
        ax1.axis('off')
        
        # 子图2: 热岛强度分类
        ax2 = axes[0, 1]
        add_basemap_to_ax(ax2)
        heat_colors = {
            '强热岛': '#d62728', '中热岛': '#ff7f0e', '弱热岛': '#ffbb78',
            '正常': '#98df8a', '弱冷岛': '#2ca02c', '冷岛': '#1f77b4', '无数据': '#cccccc'
        }
        for intensity, color in heat_colors.items():
            subset = mismatch_classified[mismatch_classified['heat_island_intensity'] == intensity]
            if len(subset) > 0:
                subset.plot(ax=ax2, color=color, label=intensity, alpha=0.7)
        study_area.boundary.plot(ax=ax2, color='black', linewidth=2)
        add_district_labels(ax2, study_area); add_map_elements(ax2)
        ax2.set_title('热岛强度分类', fontsize=14, fontweight='bold')
        ax2.legend(loc='upper right', fontsize=10)
        ax2.axis('off')
        
        # 子图3: 绿地覆盖率
        ax3 = axes[1, 0]
        add_basemap_to_ax(ax3)
        if 'green_coverage' in mismatch_classified.columns:
            mismatch_classified.plot(column='green_coverage', cmap='Greens', legend=True, ax=ax3,
                                    legend_kwds={'label': '绿地覆盖率', 'shrink': 0.8}, alpha=0.7)
        study_area.boundary.plot(ax=ax3, color='black', linewidth=2)
        add_district_labels(ax3, study_area); add_map_elements(ax3)
        ax3.set_title('绿地覆盖率分布', fontsize=14, fontweight='bold')
        ax3.axis('off')
        
        # 子图4: 降温优先区域
        ax4 = axes[1, 1]
        add_basemap_to_ax(ax4)
        if 'cooling_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['cooling_priority'] == True]
            mismatch_classified.plot(ax=ax4, color='lightgray', edgecolor='none', alpha=0.3)
            if len(priority) > 0:
                priority.plot(ax=ax4, color='red', label='降温优先区域', alpha=0.7)
        study_area.boundary.plot(ax=ax4, color='black', linewidth=2)
        add_district_labels(ax4, study_area); add_map_elements(ax4)
        ax4.set_title('降温优先干预区域', fontsize=14, fontweight='bold')
        ax4.legend(loc='upper right', fontsize=10)
        ax4.axis('off')
        
        plt.tight_layout()
        climate_path = config.CONFIG.results_dir / "maps" / "climate_regulation_super.png"
        climate_path.parent.mkdir(parents=True, exist_ok=True)
        plt.savefig(climate_path, dpi=300, bbox_inches='tight')
        plt.close()
        maps_generated.append("climate_regulation_super.png")
        
        # 保存单独的子图到专题文件夹
        print("    保存单独子图...")
        climate_dir = config.CONFIG.results_dir / "maps" / "climate"
        
        # 1. 地表温度分布
        valid_lst = mismatch_classified[mismatch_classified['lst_mean'] > 0]
        save_individual_subplot(
            valid_lst, 'lst_mean', '地表温度分布',
            climate_dir / '01_地表温度分布.png',
            cmap='RdYlBu_r', legend_label='地表温度 (°C)'
        )
        
        # 2. 热岛强度分类
        save_individual_subplot(
            mismatch_classified, 'heat_island_intensity', '热岛强度分类',
            climate_dir / '02_热岛强度分类.png',
            colors_dict=heat_colors
        )
        
        # 3. 绿地覆盖率
        if 'green_coverage' in mismatch_classified.columns:
            save_individual_subplot(
                mismatch_classified, 'green_coverage', '绿地覆盖率分布',
                climate_dir / '03_绿地覆盖率分布.png',
                cmap='Greens', legend_label='绿地覆盖率'
            )
        
        # 4. 降温优先区域
        if 'cooling_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['cooling_priority'] == True]
            if len(priority) > 0:
                # 创建优先区域图
                fig, ax = plt.subplots(1, 1, figsize=(12, 10))
                add_basemap_to_ax(ax)
                mismatch_classified.plot(ax=ax, color='lightgray', edgecolor='none', alpha=0.3)
                priority.plot(ax=ax, color='red', label='降温优先区域', alpha=0.7, edgecolor='none')
                study_area.boundary.plot(ax=ax, color='black', linewidth=2)
                add_district_labels(ax, study_area); add_map_elements(ax)
                ax.set_title('降温优先干预区域', fontsize=16, fontweight='bold', pad=20)
                ax.legend(loc='best', fontsize=12, framealpha=0.9)
                ax.axis('off')
                plt.tight_layout()
                priority_path = climate_dir / '04_降温优先干预区域.png'
                priority_path.parent.mkdir(parents=True, exist_ok=True)
                plt.savefig(priority_path, dpi=300, bbox_inches='tight')
                plt.close()
    
    # 2. 雨洪管理专题（如果有DEM）
    if "elevation_mean" in mismatch_classified.columns and "terrain_type" in mismatch_classified.columns:
        print("  生成雨洪管理专题地图...")
        fig, axes = plt.subplots(2, 2, figsize=(20, 16))
        fig.suptitle('雨洪管理与地形分析', fontsize=20, fontweight='bold')
        
        # 子图1: 高程分布
        ax1 = axes[0, 0]
        add_basemap_to_ax(ax1)
        mismatch_classified.plot(column='elevation_mean', cmap='terrain', legend=True, ax=ax1,
                                legend_kwds={'label': '高程 (米)', 'shrink': 0.8}, alpha=0.7)
        study_area.boundary.plot(ax=ax1, color='black', linewidth=2)
        add_district_labels(ax1, study_area); add_map_elements(ax1)
        ax1.set_title('高程分布', fontsize=14, fontweight='bold')
        ax1.axis('off')
        
        # 子图2: 地形类型
        ax2 = axes[0, 1]
        add_basemap_to_ax(ax2)
        terrain_colors = {
            '山地': '#8B4513', '丘陵': '#CD853F', '台地': '#DEB887',
            '平原': '#90EE90', '低地': '#87CEEB', '洼地': '#4682B4'
        }
        for terrain, color in terrain_colors.items():
            subset = mismatch_classified[mismatch_classified['terrain_type'] == terrain]
            if len(subset) > 0:
                subset.plot(ax=ax2, color=color, label=terrain, alpha=0.7)
        study_area.boundary.plot(ax=ax2, color='black', linewidth=2)
        add_district_labels(ax2, study_area); add_map_elements(ax2)
        ax2.set_title('地形类型分类', fontsize=14, fontweight='bold')
        ax2.legend(loc='upper right', fontsize=10)
        ax2.axis('off')
        
        # 子图3: 洪涝风险
        ax3 = axes[1, 0]
        add_basemap_to_ax(ax3)
        if 'flood_risk_score' in mismatch_classified.columns:
            mismatch_classified.plot(column='flood_risk_score', cmap='YlOrRd', legend=True, ax=ax3,
                                    legend_kwds={'label': '洪涝风险评分', 'shrink': 0.8}, alpha=0.7)
        study_area.boundary.plot(ax=ax3, color='black', linewidth=2)
        add_district_labels(ax3, study_area); add_map_elements(ax3)
        ax3.set_title('洪涝风险评估', fontsize=14, fontweight='bold')
        ax3.axis('off')
        
        # 子图4: 洪涝优先区域
        ax4 = axes[1, 1]
        add_basemap_to_ax(ax4)
        if 'flood_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['flood_priority'] == True]
            mismatch_classified.plot(ax=ax4, color='lightgray', edgecolor='none', alpha=0.3)
            if len(priority) > 0:
                priority.plot(ax=ax4, color='darkblue', label='洪涝优先区域', alpha=0.7)
        study_area.boundary.plot(ax=ax4, color='black', linewidth=2)
        add_district_labels(ax4, study_area); add_map_elements(ax4)
        ax4.set_title('洪涝优先干预区域', fontsize=14, fontweight='bold')
        ax4.legend(loc='upper right', fontsize=10)
        ax4.axis('off')
        
        plt.tight_layout()
        storm_path = config.CONFIG.results_dir / "maps" / "stormwater_management.png"
        plt.savefig(storm_path, dpi=300, bbox_inches='tight')
        plt.close()
        maps_generated.append("stormwater_management.png")
        
        # 保存单独的子图到专题文件夹
        print("    保存单独子图...")
        storm_dir = config.CONFIG.results_dir / "maps" / "stormwater"
        save_individual_subplot(mismatch_classified, 'elevation_mean', '高程分布', storm_dir / '01_高程分布.png', cmap='terrain', legend_label='高程 (米)')
        save_individual_subplot(mismatch_classified, 'terrain_type', '地形类型分类', storm_dir / '02_地形类型分类.png', colors_dict=terrain_colors)
        if 'flood_risk_score' in mismatch_classified.columns:
            save_individual_subplot(mismatch_classified, 'flood_risk_score', '洪涝风险评估', storm_dir / '03_洪涝风险评估.png', cmap='YlOrRd', legend_label='洪涝风险评分')
        if 'flood_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['flood_priority'] == True]
            if len(priority) > 0:
                fig, ax = plt.subplots(1, 1, figsize=(12, 10))
                add_basemap_to_ax(ax)
                mismatch_classified.plot(ax=ax, color='lightgray', edgecolor='none', alpha=0.3)
                priority.plot(ax=ax, color='darkblue', label='洪涝优先区域', alpha=0.7, edgecolor='none')
                study_area.boundary.plot(ax=ax, color='black', linewidth=2)
                add_district_labels(ax, study_area); add_map_elements(ax)
                ax.set_title('洪涝优先干预区域', fontsize=16, fontweight='bold', pad=20)
                ax.legend(loc='best', fontsize=12, framealpha=0.9)
                ax.axis('off')
                plt.tight_layout()
                (storm_dir / '04_洪涝优先干预区域.png').parent.mkdir(parents=True, exist_ok=True)
                plt.savefig(storm_dir / '04_洪涝优先干预区域.png', dpi=300, bbox_inches='tight')
                plt.close()
    
    # 3. 环境质量专题（如果有PM2.5）
    if "pm25_mean" in mismatch_classified.columns:
        print("  生成环境质量专题地图...")
        fig, axes = plt.subplots(2, 2, figsize=(20, 16))
        fig.suptitle('空气质量与PM2.5分析', fontsize=20, fontweight='bold')
        
        # 子图1: PM2.5浓度分布
        ax1 = axes[0, 0]
        add_basemap_to_ax(ax1)
        valid_pm25 = mismatch_classified[mismatch_classified['pm25_mean'] > 0]
        valid_pm25.plot(column='pm25_mean', cmap='RdYlGn_r', legend=True, ax=ax1,
                       legend_kwds={'label': 'PM2.5 (μg/m³)', 'shrink': 0.8}, alpha=0.7)
        study_area.boundary.plot(ax=ax1, color='black', linewidth=2)
        add_district_labels(ax1, study_area); add_map_elements(ax1)
        ax1.set_title('PM2.5浓度分布', fontsize=14, fontweight='bold')
        ax1.axis('off')
        
        # 子图2: 空气质量等级
        ax2 = axes[0, 1]
        add_basemap_to_ax(ax2)
        if 'air_quality' in mismatch_classified.columns:
            quality_colors = {
                '优': '#00e400', '良': '#ffff00', '轻度污染': '#ff7e00',
                '中度污染': '#ff0000', '重度污染': '#99004c', '严重污染': '#7e0023'
            }
            for quality, color in quality_colors.items():
                subset = mismatch_classified[mismatch_classified['air_quality'] == quality]
                if len(subset) > 0:
                    subset.plot(ax=ax2, color=color, label=quality, alpha=0.7)
        study_area.boundary.plot(ax=ax2, color='black', linewidth=2)
        add_district_labels(ax2, study_area); add_map_elements(ax2)
        ax2.set_title('空气质量等级', fontsize=14, fontweight='bold')
        ax2.legend(loc='upper right', fontsize=10)
        ax2.axis('off')
        
        # 子图3: PM2.5减少量
        ax3 = axes[1, 0]
        add_basemap_to_ax(ax3)
        if 'pm25_reduction' in mismatch_classified.columns:
            valid_reduction = mismatch_classified[mismatch_classified['pm25_reduction'] > 0]
            if len(valid_reduction) > 0:
                valid_reduction.plot(column='pm25_reduction', cmap='Greens', legend=True, ax=ax3,
                                    legend_kwds={'label': 'PM2.5减少量 (μg/m³)', 'shrink': 0.8}, alpha=0.7)
        study_area.boundary.plot(ax=ax3, color='black', linewidth=2)
        add_district_labels(ax3, study_area); add_map_elements(ax3)
        ax3.set_title('绿地PM2.5净化效益', fontsize=14, fontweight='bold')
        ax3.axis('off')
        
        # 子图4: 污染优先区域
        ax4 = axes[1, 1]
        add_basemap_to_ax(ax4)
        if 'pollution_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['pollution_priority'] == True]
            mismatch_classified.plot(ax=ax4, color='lightgray', edgecolor='none', alpha=0.3)
            if len(priority) > 0:
                priority.plot(ax=ax4, color='purple', label='污染优先区域', alpha=0.7)
            else:
                ax4.text(0.5, 0.5, '无污染优先区域\n(空气质量良好)', 
                        ha='center', va='center', transform=ax4.transAxes, fontsize=16)
        study_area.boundary.plot(ax=ax4, color='black', linewidth=2)
        add_district_labels(ax4, study_area); add_map_elements(ax4)
        ax4.set_title('污染优先干预区域', fontsize=14, fontweight='bold')
        ax4.legend(loc='upper right', fontsize=10)
        ax4.axis('off')
        
        plt.tight_layout()
        env_path = config.CONFIG.results_dir / "maps" / "environmental_quality.png"
        plt.savefig(env_path, dpi=300, bbox_inches='tight')
        plt.close()
        maps_generated.append("environmental_quality.png")
        
        # 保存单独的子图到专题文件夹
        print("    保存单独子图...")
        env_dir = config.CONFIG.results_dir / "maps" / "environment"
        valid_pm25 = mismatch_classified[mismatch_classified['pm25_mean'] > 0]
        if len(valid_pm25) > 0:
            save_individual_subplot(valid_pm25, 'pm25_mean', 'PM2.5浓度分布', env_dir / '01_PM25浓度分布.png', cmap='RdYlGn_r', legend_label='PM2.5 (μg/m³)')
        if 'air_quality' in mismatch_classified.columns:
            save_individual_subplot(mismatch_classified, 'air_quality', '空气质量等级', env_dir / '02_空气质量等级.png', colors_dict=quality_colors)
        if 'pm25_reduction' in mismatch_classified.columns:
            valid_reduction = mismatch_classified[mismatch_classified['pm25_reduction'] > 0]
            if len(valid_reduction) > 0:
                save_individual_subplot(valid_reduction, 'pm25_reduction', '绿地PM2.5净化效益', env_dir / '03_绿地PM25净化效益.png', cmap='Greens', legend_label='PM2.5减少量 (μg/m³)')
        if 'pollution_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['pollution_priority'] == True]
            if len(priority) > 0:
                fig, ax = plt.subplots(1, 1, figsize=(12, 10))
                add_basemap_to_ax(ax)
                mismatch_classified.plot(ax=ax, color='lightgray', edgecolor='none', alpha=0.3)
                priority.plot(ax=ax, color='purple', label='污染优先区域', alpha=0.7, edgecolor='none')
                study_area.boundary.plot(ax=ax, color='black', linewidth=2)
                add_district_labels(ax, study_area); add_map_elements(ax)
                ax.set_title('污染优先干预区域', fontsize=16, fontweight='bold', pad=20)
                ax.legend(loc='best', fontsize=12, framealpha=0.9)
                ax.axis('off')
                plt.tight_layout()
                (env_dir / '04_污染优先干预区域.png').parent.mkdir(parents=True, exist_ok=True)
                plt.savefig(env_dir / '04_污染优先干预区域.png', dpi=300, bbox_inches='tight')
                plt.close()
    
    # 4. 经济分析专题（如果有房价）
    if "price_mean" in mismatch_classified.columns and "income_level" in mismatch_classified.columns:
        print("  生成经济分析专题地图...")
        fig, axes = plt.subplots(2, 2, figsize=(20, 16))
        fig.suptitle('经济分析与环境正义', fontsize=20, fontweight='bold')
        
        # 子图1: 房价分布
        ax1 = axes[0, 0]
        add_basemap_to_ax(ax1)
        mismatch_classified.plot(column='price_mean', cmap='YlOrRd', legend=True, ax=ax1,
                                legend_kwds={'label': '房价 (元/m²)', 'shrink': 0.8}, alpha=0.7)
        study_area.boundary.plot(ax=ax1, color='black', linewidth=2)
        add_district_labels(ax1, study_area); add_map_elements(ax1)
        ax1.set_title('房价分布', fontsize=14, fontweight='bold')
        ax1.axis('off')
        
        # 子图2: 收入水平分级
        ax2 = axes[0, 1]
        add_basemap_to_ax(ax2)
        income_colors = {
            '低收入区': '#d62728', '中低收入区': '#ff7f0e',
            '中高收入区': '#2ca02c', '高收入区': '#1f77b4'
        }
        for income, color in income_colors.items():
            subset = mismatch_classified[mismatch_classified['income_level'] == income]
            if len(subset) > 0:
                subset.plot(ax=ax2, color=color, label=income, alpha=0.7)
        study_area.boundary.plot(ax=ax2, color='black', linewidth=2)
        add_district_labels(ax2, study_area); add_map_elements(ax2)
        ax2.set_title('收入水平分级', fontsize=14, fontweight='bold')
        ax2.legend(loc='upper right', fontsize=10)
        ax2.axis('off')
        
        # 子图3: 供需比（环境正义指标）
        ax3 = axes[1, 0]
        add_basemap_to_ax(ax3)
        if 'supply_index' in mismatch_classified.columns and 'demand_index' in mismatch_classified.columns:
            mismatch_classified['supply_demand_ratio'] = (
                mismatch_classified['supply_index'] / (mismatch_classified['demand_index'] + 0.01)
            )
            mismatch_classified.plot(column='supply_demand_ratio', cmap='RdYlGn', legend=True, ax=ax3,
                                    legend_kwds={'label': '供需比', 'shrink': 0.8}, vmin=0, vmax=2, alpha=0.7)
        study_area.boundary.plot(ax=ax3, color='black', linewidth=2)
        add_district_labels(ax3, study_area); add_map_elements(ax3)
        ax3.set_title('生态服务供需比', fontsize=14, fontweight='bold')
        ax3.axis('off')
        
        # 子图4: 环境正义优先区域
        ax4 = axes[1, 1]
        add_basemap_to_ax(ax4)
        if 'equity_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['equity_priority'] == True]
            mismatch_classified.plot(ax=ax4, color='lightgray', edgecolor='none', alpha=0.3)
            if len(priority) > 0:
                priority.plot(ax=ax4, color='orange', label='环境正义优先区域', alpha=0.7)
            else:
                ax4.text(0.5, 0.5, '无环境正义优先区域\n(数据不足)', 
                        ha='center', va='center', transform=ax4.transAxes, fontsize=16)
        study_area.boundary.plot(ax=ax4, color='black', linewidth=2)
        add_district_labels(ax4, study_area); add_map_elements(ax4)
        ax4.set_title('环境正义优先区域', fontsize=14, fontweight='bold')
        ax4.legend(loc='upper right', fontsize=10)
        ax4.axis('off')
        
        plt.tight_layout()
        econ_path = config.CONFIG.results_dir / "maps" / "economic_analysis.png"
        plt.savefig(econ_path, dpi=300, bbox_inches='tight')
        plt.close()
        maps_generated.append("economic_analysis.png")
        
        # 保存单独的子图到专题文件夹
        print("    保存单独子图...")
        econ_dir = config.CONFIG.results_dir / "maps" / "economic"
        save_individual_subplot(mismatch_classified, 'price_mean', '房价分布', econ_dir / '01_房价分布.png', cmap='YlOrRd', legend_label='房价 (元/m²)')
        save_individual_subplot(mismatch_classified, 'income_level', '收入水平分级', econ_dir / '02_收入水平分级.png', colors_dict=income_colors)
        if 'supply_index' in mismatch_classified.columns and 'demand_index' in mismatch_classified.columns:
            mismatch_classified['supply_demand_ratio'] = mismatch_classified['supply_index'] / (mismatch_classified['demand_index'] + 0.01)
            save_individual_subplot(mismatch_classified, 'supply_demand_ratio', '生态服务供需比', econ_dir / '03_生态服务供需比.png', cmap='RdYlGn', legend_label='供需比', vmin=0, vmax=2)
        if 'equity_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['equity_priority'] == True]
            if len(priority) > 0:
                fig, ax = plt.subplots(1, 1, figsize=(12, 10))
                add_basemap_to_ax(ax)
                mismatch_classified.plot(ax=ax, color='lightgray', edgecolor='none', alpha=0.3)
                priority.plot(ax=ax, color='orange', label='环境正义优先区域', alpha=0.7, edgecolor='none')
                study_area.boundary.plot(ax=ax, color='black', linewidth=2)
                add_district_labels(ax, study_area); add_map_elements(ax)
                ax.set_title('环境正义优先区域', fontsize=16, fontweight='bold', pad=20)
                ax.legend(loc='best', fontsize=12, framealpha=0.9)
                ax.axis('off')
                plt.tight_layout()
                (econ_dir / '04_环境正义优先区域.png').parent.mkdir(parents=True, exist_ok=True)
                plt.savefig(econ_dir / '04_环境正义优先区域.png', dpi=300, bbox_inches='tight')
                plt.close()
    
    # 5. 综合分析地图
    print("  生成综合分析地图...")
    fig, axes = plt.subplots(2, 2, figsize=(20, 16))
    fig.suptitle('蓝绿空间综合供需分析', fontsize=20, fontweight='bold')
    
    # 子图1: 供给指数
    ax1 = axes[0, 0]
    add_basemap_to_ax(ax1)
    if 'supply_index' in mismatch_classified.columns:
        mismatch_classified.plot(column='supply_index', cmap='Greens', legend=True, ax=ax1,
                                legend_kwds={'label': '供给指数', 'shrink': 0.8}, alpha=0.7)
    study_area.boundary.plot(ax=ax1, color='black', linewidth=2)
    add_district_labels(ax1, study_area); add_map_elements(ax1)
    ax1.set_title('生态服务供给', fontsize=14, fontweight='bold')
    ax1.axis('off')
    
    # 子图2: 需求指数
    ax2 = axes[0, 1]
    add_basemap_to_ax(ax2)
    if 'demand_index' in mismatch_classified.columns:
        mismatch_classified.plot(column='demand_index', cmap='Reds', legend=True, ax=ax2,
                                legend_kwds={'label': '需求指数', 'shrink': 0.8}, alpha=0.7)
    study_area.boundary.plot(ax=ax2, color='black', linewidth=2)
    add_district_labels(ax2, study_area); add_map_elements(ax2)
    ax2.set_title('生态服务需求', fontsize=14, fontweight='bold')
    ax2.axis('off')
    
    # 子图3: 供需错配
    ax3 = axes[1, 0]
    add_basemap_to_ax(ax3)
    if 'mismatch_gap' in mismatch_classified.columns:
        mismatch_classified.plot(column='mismatch_gap', cmap='RdYlGn_r', legend=True, ax=ax3,
                                legend_kwds={'label': '错配指数', 'shrink': 0.8}, alpha=0.7)
    study_area.boundary.plot(ax=ax3, color='black', linewidth=2)
    add_district_labels(ax3, study_area); add_map_elements(ax3)
    ax3.set_title('供需错配程度', fontsize=14, fontweight='bold')
    ax3.axis('off')
    
    # 子图4: 错配分类
    ax4 = axes[1, 1]
    add_basemap_to_ax(ax4)
    if 'mismatch_class' in mismatch_classified.columns:
        mismatch_colors = {
            '供给过剩': '#2ca02c', '供给略高': '#98df8a', '平衡': '#ffbb78',
            '需求略高': '#ff7f0e', '需求过剩': '#d62728'
        }
        for mismatch_type, color in mismatch_colors.items():
            subset = mismatch_classified[mismatch_classified['mismatch_class'] == mismatch_type]
            if len(subset) > 0:
                subset.plot(ax=ax4, color=color, label=mismatch_type, alpha=0.7)
    study_area.boundary.plot(ax=ax4, color='black', linewidth=2)
    add_district_labels(ax4, study_area); add_map_elements(ax4)
    ax4.set_title('供需错配分类', fontsize=14, fontweight='bold')
    ax4.legend(loc='upper right', fontsize=10)
    ax4.axis('off')
    
    plt.tight_layout()
    comp_path = config.CONFIG.results_dir / "maps" / "comprehensive_analysis_super.png"
    comp_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(comp_path, dpi=300, bbox_inches='tight')
    plt.close()
    maps_generated.append("comprehensive_analysis_super.png")
    
    # 保存单独的子图到专题文件夹
    print("    保存单独子图...")
    comp_dir = config.CONFIG.results_dir / "maps" / "comprehensive"
    
    if 'supply_index' in mismatch_classified.columns:
        save_individual_subplot(mismatch_classified, 'supply_index', '生态服务供给', 
                              comp_dir / '01_生态服务供给.png', cmap='Greens', legend_label='供给指数')
    
    if 'demand_index' in mismatch_classified.columns:
        save_individual_subplot(mismatch_classified, 'demand_index', '生态服务需求',
                              comp_dir / '02_生态服务需求.png', cmap='Reds', legend_label='需求指数')
    
    if 'mismatch_gap' in mismatch_classified.columns:
        save_individual_subplot(mismatch_classified, 'mismatch_gap', '供需错配程度',
                              comp_dir / '03_供需错配程度.png', cmap='RdYlGn_r', legend_label='错配指数')
    
    if 'mismatch_class' in mismatch_classified.columns:
        save_individual_subplot(mismatch_classified, 'mismatch_class', '供需错配分类',
                              comp_dir / '04_供需错配分类.png', colors_dict=mismatch_colors)
    
    # ========== 机器学习优化策略 ==========
    print("\n" + "="*60)
    print("生成机器学习优化策略...")
    print("="*60)
    
    try:
        from src import ml_optimization as ml_opt
        
        # 1. 识别平衡样本（供需平衡且供给水平高）
        print("\n[1/5] 识别供需平衡样本...")
        balanced_samples = ml_opt.identify_balanced_samples(
            mismatch_classified, 
            balance_threshold=0.2,
            min_supply_percentile=60.0  # 只选择供给水平在60%分位以上的平衡样本
        )
        
        if len(balanced_samples) >= 10:
            # 2. 识别失配区域（需求过剩区）
            print("\n[2/5] 识别供给不足区域...")
            if 'mismatch_class' in mismatch_classified.columns:
                deficit_mask = mismatch_classified['mismatch_class'].isin(['需求略高', '需求过剩'])
                deficit_areas = mismatch_classified[deficit_mask].copy()
                print(f"  ✓ 识别出 {len(deficit_areas)} 个供给不足区域")
            else:
                # 回退方案：使用供需差
                if 'mismatch_gap' in mismatch_classified.columns:
                    deficit_areas = mismatch_classified[mismatch_classified['mismatch_gap'] > 0].copy()
                    print(f"  ✓ 识别出 {len(deficit_areas)} 个供给不足区域")
                else:
                    deficit_areas = mismatch_classified.head(0)
            
            if len(deficit_areas) > 0:
                # 3. 生成优化策略
                print("\n[3/5] 训练随机森林模型并生成优化策略...")
                result_gdf, importance_df, strategies_df, metrics = ml_opt.generate_optimization_strategies(
                    deficit_areas,
                    balanced_samples,
                    target_type='supply_deficit'
                )
                
                # 4. 优先级分类
                print("\n[4/5] 对优化策略进行优先级分类...")
                strategies_df = ml_opt.classify_optimization_priority(strategies_df)
                
                # 5. 生成报告
                print("\n[5/5] 生成机器学习优化报告...")
                ml_output_dir = config.CONFIG.results_dir / "reports" / "ml_optimization"
                ml_opt.generate_ml_optimization_report(
                    strategies_df,
                    importance_df,
                    str(ml_output_dir),
                    metrics
                )
                
                print(f"\n✓ 机器学习优化策略生成完成！")
                print(f"  报告位置: {ml_output_dir}")
            else:
                print("  ⚠ 未发现供给不足区域，跳过优化策略生成")
        else:
            print(f"  ⚠ 平衡样本不足（{len(balanced_samples)} < 10），跳过机器学习优化")
    
    except Exception as e:
        print(f"  ⚠ 机器学习优化失败: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n" + "="*60)
    print("超级增强版流程完成！")
    print("="*60)
    print("\n生成的成果:")
    print(f"  1. 分区统计表: {stats_path}")
    print(f"  2. 分区报告: {report_path}")
    for i, map_name in enumerate(maps_generated, 3):
        print(f"  {i}. 专题地图: {map_name}")
    print(f"  {len(maps_generated)+3}. 机器学习优化报告: reports/ml_optimization/")


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="超级增强版蓝绿空间分析")
    parser.add_argument("--force", action="store_true", help="强制重新运行所有步骤")
    parser.add_argument("--preprocess-only", action="store_true", help="只执行数据预处理")
    parser.add_argument("--show-road-labels", action="store_true", help="在地图上显示主干道路名")
    
    args = parser.parse_args()
    
    main(force_rerun=args.force, preprocess_only=args.preprocess_only, show_road_labels=args.show_road_labels)

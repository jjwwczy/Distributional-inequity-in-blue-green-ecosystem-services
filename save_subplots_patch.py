# 这个文件包含需要添加到main_super_enhanced.py中的子图保存代码片段

# ========== 雨洪管理专题 - 在plt.close()后添加 ==========
雨洪_code = """
        # 保存单独的子图到专题文件夹
        print("    保存单独子图...")
        storm_dir = config.CONFIG.results_dir / "maps" / "stormwater"
        
        # 1. 高程分布
        save_individual_subplot(
            mismatch_classified, 'elevation_mean', '高程分布',
            storm_dir / '01_高程分布.png',
            cmap='terrain', legend_label='高程 (米)'
        )
        
        # 2. 地形类型
        save_individual_subplot(
            mismatch_classified, 'terrain_type', '地形类型分类',
            storm_dir / '02_地形类型分类.png',
            colors_dict=terrain_colors
        )
        
        # 3. 洪涝风险
        if 'flood_risk_score' in mismatch_classified.columns:
            save_individual_subplot(
                mismatch_classified, 'flood_risk_score', '洪涝风险评估',
                storm_dir / '03_洪涝风险评估.png',
                cmap='YlOrRd', legend_label='洪涝风险评分'
            )
        
        # 4. 洪涝优先区域
        if 'flood_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['flood_priority'] == True]
            if len(priority) > 0:
                fig, ax = plt.subplots(1, 1, figsize=(12, 10))
                add_basemap_to_ax(ax)
                mismatch_classified.plot(ax=ax, color='lightgray', edgecolor='none', alpha=0.3)
                priority.plot(ax=ax, color='darkblue', label='洪涝优先区域', alpha=0.7, edgecolor='none')
                study_area.boundary.plot(ax=ax, color='black', linewidth=2)
                ax.set_title('洪涝优先干预区域', fontsize=16, fontweight='bold', pad=20)
                ax.legend(loc='best', fontsize=12, framealpha=0.9)
                ax.axis('off')
                plt.tight_layout()
                priority_path = storm_dir / '04_洪涝优先干预区域.png'
                priority_path.parent.mkdir(parents=True, exist_ok=True)
                plt.savefig(priority_path, dpi=300, bbox_inches='tight')
                plt.close()
"""

# ========== 环境质量专题 - 在plt.close()后添加 ==========
环境_code = """
        # 保存单独的子图到专题文件夹
        print("    保存单独子图...")
        env_dir = config.CONFIG.results_dir / "maps" / "environment"
        
        # 1. PM2.5浓度分布
        valid_pm25 = mismatch_classified[mismatch_classified['pm25_mean'] > 0]
        if len(valid_pm25) > 0:
            save_individual_subplot(
                valid_pm25, 'pm25_mean', 'PM2.5浓度分布',
                env_dir / '01_PM25浓度分布.png',
                cmap='RdYlGn_r', legend_label='PM2.5 (μg/m³)'
            )
        
        # 2. 空气质量等级
        if 'air_quality' in mismatch_classified.columns:
            save_individual_subplot(
                mismatch_classified, 'air_quality', '空气质量等级',
                env_dir / '02_空气质量等级.png',
                colors_dict=quality_colors
            )
        
        # 3. PM2.5减少量
        if 'pm25_reduction' in mismatch_classified.columns:
            valid_reduction = mismatch_classified[mismatch_classified['pm25_reduction'] > 0]
            if len(valid_reduction) > 0:
                save_individual_subplot(
                    valid_reduction, 'pm25_reduction', '绿地PM2.5净化效益',
                    env_dir / '03_绿地PM25净化效益.png',
                    cmap='Greens', legend_label='PM2.5减少量 (μg/m³)'
                )
        
        # 4. 污染优先区域
        if 'pollution_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['pollution_priority'] == True]
            if len(priority) > 0:
                fig, ax = plt.subplots(1, 1, figsize=(12, 10))
                add_basemap_to_ax(ax)
                mismatch_classified.plot(ax=ax, color='lightgray', edgecolor='none', alpha=0.3)
                priority.plot(ax=ax, color='purple', label='污染优先区域', alpha=0.7, edgecolor='none')
                study_area.boundary.plot(ax=ax, color='black', linewidth=2)
                ax.set_title('污染优先干预区域', fontsize=16, fontweight='bold', pad=20)
                ax.legend(loc='best', fontsize=12, framealpha=0.9)
                ax.axis('off')
                plt.tight_layout()
                priority_path = env_dir / '04_污染优先干预区域.png'
                priority_path.parent.mkdir(parents=True, exist_ok=True)
                plt.savefig(priority_path, dpi=300, bbox_inches='tight')
                plt.close()
"""

# ========== 经济分析专题 - 在plt.close()后添加 ==========
经济_code = """
        # 保存单独的子图到专题文件夹
        print("    保存单独子图...")
        econ_dir = config.CONFIG.results_dir / "maps" / "economic"
        
        # 1. 房价分布
        save_individual_subplot(
            mismatch_classified, 'price_mean', '房价分布',
            econ_dir / '01_房价分布.png',
            cmap='YlOrRd', legend_label='房价 (元/m²)'
        )
        
        # 2. 收入水平分级
        save_individual_subplot(
            mismatch_classified, 'income_level', '收入水平分级',
            econ_dir / '02_收入水平分级.png',
            colors_dict=income_colors
        )
        
        # 3. 供需比
        if 'supply_index' in mismatch_classified.columns and 'demand_index' in mismatch_classified.columns:
            mismatch_classified['supply_demand_ratio'] = (
                mismatch_classified['supply_index'] / (mismatch_classified['demand_index'] + 0.01)
            )
            save_individual_subplot(
                mismatch_classified, 'supply_demand_ratio', '生态服务供需比',
                econ_dir / '03_生态服务供需比.png',
                cmap='RdYlGn', legend_label='供需比', vmin=0, vmax=2
            )
        
        # 4. 环境正义优先区域
        if 'equity_priority' in mismatch_classified.columns:
            priority = mismatch_classified[mismatch_classified['equity_priority'] == True]
            if len(priority) > 0:
                fig, ax = plt.subplots(1, 1, figsize=(12, 10))
                add_basemap_to_ax(ax)
                mismatch_classified.plot(ax=ax, color='lightgray', edgecolor='none', alpha=0.3)
                priority.plot(ax=ax, color='orange', label='环境正义优先区域', alpha=0.7, edgecolor='none')
                study_area.boundary.plot(ax=ax, color='black', linewidth=2)
                ax.set_title('环境正义优先区域', fontsize=16, fontweight='bold', pad=20)
                ax.legend(loc='best', fontsize=12, framealpha=0.9)
                ax.axis('off')
                plt.tight_layout()
                priority_path = econ_dir / '04_环境正义优先区域.png'
                priority_path.parent.mkdir(parents=True, exist_ok=True)
                plt.savefig(priority_path, dpi=300, bbox_inches='tight')
                plt.close()
"""

print("代码片段已准备好，请手动添加到main_super_enhanced.py中对应位置")

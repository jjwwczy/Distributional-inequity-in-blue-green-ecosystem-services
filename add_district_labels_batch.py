"""
批量添加县名标注到main_super_enhanced.py中的所有地图
"""
import re

# 读取文件
with open('main_super_enhanced.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义替换模式：在 study_area.boundary.plot 后添加 add_district_labels
# 但要避免重复添加（如果已经有了就跳过）
pattern = r'(study_area\.boundary\.plot\(ax=ax\d+, color=[\'"]black[\'"], linewidth=\d+\))\n(?!        add_district_labels)'

replacement = r'\1\n        add_district_labels(ax\g<2>, study_area)'

# 需要手动处理，因为ax变量名不同
# 让我们找到所有需要添加的位置

lines = content.split('\n')
new_lines = []
i = 0

while i < len(lines):
    line = lines[i]
    new_lines.append(line)
    
    # 检查是否是 study_area.boundary.plot 行
    if 'study_area.boundary.plot' in line and 'color=' in line:
        # 检查下一行是否已经有 add_district_labels
        if i + 1 < len(lines) and 'add_district_labels' not in lines[i + 1]:
            # 提取ax变量名
            ax_match = re.search(r'ax=(\w+)', line)
            if ax_match:
                ax_name = ax_match.group(1)
                # 获取当前行的缩进
                indent = len(line) - len(line.lstrip())
                # 添加 add_district_labels 行
                new_lines.append(' ' * indent + f'add_district_labels({ax_name}, study_area)')
    
    i += 1

# 写回文件
new_content = '\n'.join(new_lines)
with open('main_super_enhanced_with_labels.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("✓ 已生成 main_super_enhanced_with_labels.py")
print("  请检查后替换原文件")

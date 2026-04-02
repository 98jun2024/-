"""
进阶版房源地图可视化模块 (mapping_heatmap.py)
功能：读取已包含坐标的数据 -> 画5公里通勤圈 -> 铺设单价热力图 -> 添加图层控制
"""

import pandas as pd
import folium
from folium.plugins import HeatMap
import os

def main():
    print("1. 正在读取已固化的带坐标数据...")
    # 直接读取你上一步生成的带有 lat 和 lng 的数据，秒开！不需要再等API！
    file_path = 'data/processed/houses_with_location.csv'
    
    if not os.path.exists(file_path):
        print(f"找不到文件 {file_path}，请确保你已经成功运行过 mapping.py！")
        return
        
    df = pd.read_csv(file_path)
    
    # 剔除单价为空的异常数据（热力图必须要有数值支撑）
    df_clean = df.dropna(subset=['lat', 'lng', 'unit_price']).copy()
    print(f"成功加载 {len(df_clean)} 套带坐标和单价的房源。")

    print("\n2. 开始生成包含【通勤圈】和【热力图】的高级交互地图...")
    
    # 北邮的坐标
    WORK_LOCATION_NAME = '北京邮电大学'
    WORK_COORDS = (39.9673, 116.3643)
    GOOD_DISTANCE_KM = 5.0

    # 创建底层地图
    m = folium.Map(location=[WORK_COORDS[0], WORK_COORDS[1]], zoom_start=11, tiles='CartoDB positron')

    # 【亮点1】：画一个 5 公里的透明通勤圈
    folium.Circle(
        location=[WORK_COORDS[0], WORK_COORDS[1]],
        radius=GOOD_DISTANCE_KM * 1000,  # folium 的 radius 单位是米
        color='#3388ff',
        fill=True,
        fill_opacity=0.1, # 透明度调低，避免遮挡
        dash_array='5, 5',
        popup=f'<b>{WORK_LOCATION_NAME} {GOOD_DISTANCE_KM}公里通勤圈</b>'
    ).add_to(m)

    # 标记工作地点
    folium.Marker(
        location=[WORK_COORDS[0], WORK_COORDS[1]],
        popup=f"<b>{WORK_LOCATION_NAME}</b>",
        icon=folium.Icon(color='blue', icon='info-sign')
    ).add_to(m)

    # 【亮点2】：准备热力图数据并叠加
    # 格式要求：[[纬度, 经度, 权重], [纬度, 经度, 权重]...]
    # 我们用单价 (unit_price) 作为热度权重！
    heat_data = []
    for index, row in df_clean.iterrows():
        if row['unit_price'] > 0:
            # 为了防止几套几千万的豪宅把其他颜色盖住，权重直接用原始单价即可
            heat_data.append([row['lat'], row['lng'], float(row['unit_price'])])
            
    # 添加热力图层 (name属性方便我们在地图右上角控制开关)
    HeatMap(
        heat_data, 
        name='北京二手房单价热力图', 
        radius=15,    # 光晕半径，数值越大颜色连成一片
        blur=10,      # 边缘模糊度
        max_zoom=13   # 放大到一定程度后热力点会清晰化
    ).add_to(m)

    # 批量把房源散点（红绿点）打到地图上
    # 把散点装进一个 FeatureGroup 里，方便我们一键隐藏/显示
    marker_group = folium.FeatureGroup(name='房源具体散点')
    
    for index, row in df_clean.iterrows():
        dist = row['distance_to_work']
        
        # 距离判断：圈内绿点，圈外红点
        point_color = 'green' if dist <= GOOD_DISTANCE_KM else 'red'

        popup_info = f"""
        <b>{row['community']}</b><br>
        总价: {row['total_price_w']} 万<br>
        单价: {row['unit_price']} 元/㎡<br>
        距离: {dist} 公里
        """
        
        folium.CircleMarker(
            location=[row['lat'], row['lng']],
            radius=4,
            popup=folium.Popup(popup_info, max_width=250),
            color=point_color,
            fill=True,
            fill_color=point_color,
            fill_opacity=0.8
        ).add_to(marker_group)
        
    # 把散点组加入地图
    marker_group.add_to(m)

    # 【亮点3】：添加图层控制器！(极其重要)
    # 这会在地图右上角生成一个菜单，让你能勾选/取消热力图或散点图
    folium.LayerControl().add_to(m)

    # 保存地图
    os.makedirs('reports', exist_ok=True)
    map_file = 'reports/house_map_heatmap.html'
    m.save(map_file)
    
    print(f"\n🎉 帅炸了！带有图层控制的热力图已生成: {map_file}")
    print("👉 去 VS Code 左侧找到它，右键用浏览器打开。注意看右上角的图层控制按钮！")

if __name__ == "__main__":
    main()
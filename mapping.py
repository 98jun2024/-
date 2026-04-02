"""
房源地图可视化模块 (mapping.py)
功能：批量调用百度API转换经纬度 -> 计算距离 -> 生成HTML交互地图
"""

import pandas as pd
import requests
import time
import folium
from geopy.distance import geodesic
from tqdm import tqdm
import os

# ================= 配置区域 =================
# 1. 填入你刚才在百度开放平台申请的 AK
BAIDU_AK = 'HMYsGiu5mdNo67ZoquAPign9RIKSBYIU'

# 2. 填入你最新爬取到的二手房 CSV 文件路径 (请根据你的实际文件名修改)
CSV_FILE_PATH = './data/beijing_rental_data.csv' 

# 3. 设定工作地点 (北京邮电大学西土城校区的大致经纬度)
# 注意：geopy 计算距离时，坐标格式必须是 (纬度lat, 经度lng)
WORK_LOCATION_NAME = '北京邮电大学'
WORK_COORDS = (39.9673, 116.3643) 

# 4. 设定距离阈值（公里），用于区分红绿点
GOOD_DISTANCE_KM = 5.0  # 5公里以内标绿色，以外标红色
# ============================================

def get_coordinates(address, ak):
    """
    调用百度地图API，将文字地址转换为经纬度
    """
    url = f"https://api.map.baidu.com/geocoding/v3/?address={address}&output=json&ak={ak}"
    try:
        response = requests.get(url, timeout=5).json()
        if response['status'] == 0:
            location = response['result']['location']
            # 百度API返回的是 {'lng': 经度, 'lat': 纬度}
            return location['lat'], location['lng']
        else:
            return None, None
    except Exception as e:
        print(f"获取 {address} 坐标失败: {e}")
        return None, None

def main():
    print("1. 正在读取房源数据...")
    if not os.path.exists(CSV_FILE_PATH):
        print(f"找不到文件: {CSV_FILE_PATH}，请检查路径是否正确！")
        return
        
    df = pd.read_csv(CSV_FILE_PATH)
    
    # 为了测试，如果你爬了几千条数据，API可能会调用很久
    # 我们先取前 100 条数据画图测试，跑通了你再把这行注释掉跑全量！
    
    
    # 【新增代码】：如果表里没有全地址，就临时用“北京市 + 区域 + 小区”拼一个出来
    if 'full_address' not in df.columns:
        df['full_address'] = '北京市' + df['district'].astype(str) + df['community'].astype(str)

    

    # 准备新列存放坐标和距离
    df['lat'] = None
    df['lng'] = None
    df['distance_to_work'] = None

    print("\n2. 开始调用百度API获取经纬度 (可能需要一些时间，请耐心等待)...")
    # 使用 tqdm 显示进度条
    for index, row in tqdm(df.iterrows(), total=len(df)):
        address = row['full_address']
        if pd.isna(address) or not address:
            continue
            
        lat, lng = get_coordinates(address, BAIDU_AK)
        if lat and lng:
            df.at[index, 'lat'] = lat
            df.at[index, 'lng'] = lng
            
            # 计算到工作地的直线距离 (单位：公里)
            house_coords = (lat, lng)
            dist = geodesic(WORK_COORDS, house_coords).kilometers
            df.at[index, 'distance_to_work'] = round(dist, 2)
            
        # 遵守API调用频率限制，稍微停顿一下
        time.sleep(0.1)

    # 过滤掉没有获取到坐标的废数据
    df_clean = df.dropna(subset=['lat', 'lng', 'distance_to_work']).copy()
    print(f"\n成功获取坐标并计算距离的房源共: {len(df_clean)} 套")

    # 保存一份带有经纬度的新数据，以后做预测就不需要重复调用API了
    os.makedirs('data/processed', exist_ok=True)
    processed_file = 'data/processed/houses_with_location.csv'
    df_clean.to_csv(processed_file, index=False, encoding='utf-8-sig')
    print(f"带坐标的数据已保存至: {processed_file}")

    print("\n3. 开始生成交互式地图...")
    # 创建底层地图，中心点设为北邮
    m = folium.Map(location=[WORK_COORDS[0], WORK_COORDS[1]], zoom_start=11, tiles='CartoDB positron')

    # 在地图上标记工作地点 (蓝色特殊标记)
    folium.Marker(
        location=[WORK_COORDS[0], WORK_COORDS[1]],
        popup=f"<b>{WORK_LOCATION_NAME}</b>",
        icon=folium.Icon(color='blue', icon='info-sign')
    ).add_to(m)

    # 批量把房源打到地图上
    for index, row in df_clean.iterrows():
        dist = row['distance_to_work']
        price = row['total_price_w']
        unit_price = row['unit_price']
        
        # 距离判断：近的标绿色，远的标红色
        if dist <= GOOD_DISTANCE_KM:
            point_color = 'green'
        else:
            point_color = 'red'

        # 鼠标点击标点时弹出的卡片信息
        popup_info = f"""
        <b>{row['community']}</b><br>
        总价: {price} 万<br>
        单价: {unit_price} 元/㎡<br>
        距离北邮: {dist} 公里
        """
        
        folium.CircleMarker(
            location=[row['lat'], row['lng']],
            radius=5, # 圆点大小
            popup=folium.Popup(popup_info, max_width=250),
            color=point_color,
            fill=True,
            fill_color=point_color,
            fill_opacity=0.7
        ).add_to(m)

    # 保存地图为网页文件
    os.makedirs('reports', exist_ok=True)
    map_file = 'reports/house_map.html'
    m.save(map_file)
    print(f"\n🎉 大功告成！地图已生成: {map_file}")
    print("👉 请在 VS Code 左侧资源管理器中找到该 .html 文件，右键选择 '在默认浏览器中打开' (Open In Default Browser) 即可查看！")

if __name__ == "__main__":
    main()
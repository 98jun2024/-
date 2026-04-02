"""
二手房价格预测模块 (prediction.py)
核心算法：随机森林回归 (Random Forest Regressor)
功能：清洗数据 -> 拆分训练集 -> 训练模型 -> 评估准确率 -> 输出特征重要度图表
"""

import pandas as pd
import numpy as np
import os
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, r2_score
import matplotlib.pyplot as plt
import seaborn as sns
from xgboost import XGBRegressor
# 解决画图时中文显示为方块的问题 (兼容 Windows 和 Mac)
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False

def main():
    print("1. 正在加载带有地理坐标的房源数据...")
    file_path = 'data/processed/houses_with_location.csv'
    if not os.path.exists(file_path):
        print(f"❌ 找不到文件 {file_path}，请确保 mapping.py 已成功生成该文件！")
        return
        
    df = pd.read_csv(file_path)

    print("\n2. 开始数据清洗与特征工程...")
    # 挑选出对预测“总价”最有帮助的核心特征 (Features)
    features = ['area', 'bedrooms', 'living_rooms', 'distance_to_work', 'build_year']
    target = 'total_price_w'  # 我们的预测目标：总价(万元)

    # 第一步清洗：如果总价、面积、距离有缺失，这数据就废了，直接删掉
    df_clean = df.dropna(subset=[target, 'area', 'distance_to_work']).copy()

    # 第二步清洗：很多老房子爬不到建筑年份，我们用所有房子的“中位数年份”来填补空缺
    if 'build_year' in df_clean.columns:
        median_year = df_clean['build_year'].median()
        df_clean['build_year'] = df_clean['build_year'].fillna(median_year)
    else:
        print("⚠️ 警告：数据中缺少 'build_year' 字段，将不使用该特征。")
        features.remove('build_year')

    # 把特征数据(X)和目标结果(y)提取出来
    X = df_clean[features]
    y = df_clean[target]

    print(f"✅ 清洗完毕！共保留 {len(df_clean)} 套有效房源用于训练。")

    print("\n3. 正在拆分数据集 (80%用于学习，20%用于考试)...")
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

    print("\n4. 🤖 正在训练【随机森林回归模型】 (雇佣100个虚拟中介)...")
    # n_estimators=100 代表构建100棵决策树
    rf_model =RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    rf_model.fit(X_train, y_train)
    print("5. 🚀 正在训练模型 B：XGBoost (极端梯度提升树)...")
    xgb_model = XGBRegressor(n_estimators=100, learning_rate=0.1, random_state=42, n_jobs=-1)
    xgb_model.fit(X_train, y_train)
    xgb_pred = xgb_model.predict(X_test)
    
    xgb_mae = mean_absolute_error(y_test, xgb_pred)
    xgb_r2 = r2_score(y_test, xgb_pred)


    print("\n5. 🎓 模型训练完毕，正在进行“闭卷考试”评估性能...")
    # 让模型去预测那 20% 没见过的数据
    y_pred = rf_model.predict(X_test)
    
    # 算分：MAE (预测值和真实值平均差了多少万)
    rf_mae = mean_absolute_error(y_test, y_pred)
    # 算分：R2 (模型对房价变动的解释力，最高为1.0)
    rf_r2 = r2_score(y_test, y_pred)
    
    print("=" * 40)
    print(f"📉 随机森林平均绝对误差 (MAE): {rf_mae:.2f} 万元,XGBOOST平均绝对误差 (MAE): {xgb_mae:.2f} 万元")
    print(f"🎯 模型准确度得分 (R² Score): {rf_r2:.4f}, XGBOOST R² Score: {xgb_r2:.4f}")
    print("=" * 40)
    
    if xgb_r2 > rf_r2:
        print("🌟 评价：XGBoost模型神准！模型已经精准掌握了北京房价的财富密码！")
    
    else:
        print("⚠️ 评价：随机森林更好")



        print("\n6. 📊 正在生成【模型对比】与【特征重要度】双子图...")
    
  # ==========================================
    # 📊 生成专业的【四宫格】综合数据看板
    # ==========================================
    print("\n6. 📊 正在生成【四大核心分析】综合看板...")
    
    # 设置一张大画布，分成 2行2列 (共4块区域)
    fig, axes = plt.subplots(2, 2, figsize=(16, 12))
    
    # --- 准备：统一的特征中文名 ---
    name_map = {
        'area': '房屋面积',
        'bedrooms': '卧室数量',
        'living_rooms': '客厅数量',
        'distance_to_work': '距北邮距离',
        'build_year': '建筑年份'
    }
    feature_names_cn = [name_map.get(f, f) for f in features]

    # ---------------------------------------------------
    # 🌟 左上 (axes[0, 0])：随机森林的特征重要度
    # ---------------------------------------------------
    rf_importances = rf_model.feature_importances_
    rf_feat_imp = pd.DataFrame({'特征': feature_names_cn, '重要度': rf_importances})
    rf_feat_imp = rf_feat_imp.sort_values(by='重要度', ascending=False)
    
    sns.barplot(x='重要度', y='特征', data=rf_feat_imp, ax=axes[0, 0], hue='特征', palette='Greens_r', legend=False)
    axes[0, 0].set_title('随机森林 (Random Forest) 核心特征权重', fontsize=14, pad=10)
    axes[0, 0].set_xlabel('影响权重', fontsize=12)
    axes[0, 0].set_ylabel('')

    # ---------------------------------------------------
    # 🌟 右上 (axes[0, 1])：XGBoost的特征重要度
    # ---------------------------------------------------
    xgb_importances = xgb_model.feature_importances_
    xgb_feat_imp = pd.DataFrame({'特征': feature_names_cn, '重要度': xgb_importances})
    xgb_feat_imp = xgb_feat_imp.sort_values(by='重要度', ascending=False)
    
    sns.barplot(x='重要度', y='特征', data=xgb_feat_imp, ax=axes[0, 1], hue='特征', palette='Oranges_r', legend=False)
    axes[0, 1].set_title('梯度提升树 (XGBoost) 核心特征权重', fontsize=14, pad=10)
    axes[0, 1].set_xlabel('影响权重', fontsize=12)
    axes[0, 1].set_ylabel('')

    # ---------------------------------------------------
    # 🌟 左下 (axes[1, 0])：模型解释力 R2 对比图
    # ---------------------------------------------------
    models = ['随机森林\n(Random Forest)', '梯度提升树\n(XGBoost)']
    r2_scores = [rf_r2, xgb_r2]
    
    sns.barplot(x=models, y=r2_scores, ax=axes[1, 0], hue=models, palette='Blues', legend=False)
    axes[1, 0].set_title('模型解释力 (R² Score) 准度对比 (越高越好)', fontsize=14, pad=10)
    axes[1, 0].set_ylabel('R² 分数', fontsize=12)
    
    # 动态适应Y轴（兼容小数据量时可能出现的负分情况）
    y_min_r2 = min(0, min(r2_scores) - 0.1)
    y_max_r2 = max(max(r2_scores) + 0.1, 1.0)
    axes[1, 0].set_ylim(y_min_r2, y_max_r2) 
    
    for i, v in enumerate(r2_scores):
        offset = 0.02 if v >= 0 else -0.05  # 如果是负分，字写在柱子下面
        axes[1, 0].text(i, v + offset, f"{v:.4f}", color='black', ha='center', fontweight='bold')

    # ---------------------------------------------------
    # 🌟 右下 (axes[1, 1])：模型误差 MAE 对比图
    # ---------------------------------------------------
    mae_scores = [rf_mae, xgb_mae]
    
    sns.barplot(x=models, y=mae_scores, ax=axes[1, 1], hue=models, palette='Reds', legend=False)
    axes[1, 1].set_title('预测绝对误差 (MAE) 距离对比 (越低越好)', fontsize=14, pad=10)
    axes[1, 1].set_ylabel('平均误差金额 (万元)', fontsize=12)
    
    # 动态适应Y轴（给顶部留点写字的空间）
    y_max_mae = max(mae_scores) * 1.2
    axes[1, 1].set_ylim(0, y_max_mae)
    
    for i, v in enumerate(mae_scores):
        axes[1, 1].text(i, v + (y_max_mae * 0.02), f"{v:.2f} 万", color='black', ha='center', fontweight='bold')

    # ---------------------------------------------------
    # 整体排版并保存
    # ---------------------------------------------------
    plt.tight_layout()
    
    os.makedirs('reports', exist_ok=True)
    plot_path = 'reports/model_comparison_dashboard.png'
    plt.savefig(plot_path, dpi=300)
    print(f"🎉 帅炸了！四宫格数据看板已保存至: {plot_path}")

if __name__ == "__main__":
    main()
    """
    print("\n6. 📊 正在生成【房价决定因素】核心图表...")
    # 看看在这 100 个中介眼里，哪个特征最影响房价？
    importances = model.feature_importances_
    
    # 为了图表好看，把英文特征名换成中文
    feature_names_cn = []
    for f in features:
        if f == 'area': feature_names_cn.append('房屋面积')
        elif f == 'bedrooms': feature_names_cn.append('卧室数量')
        elif f == 'living_rooms': feature_names_cn.append('客厅数量')
        elif f == 'distance_to_work': feature_names_cn.append('通勤距离(距北邮)')
        elif f == 'build_year': feature_names_cn.append('建筑年份')
        else: feature_names_cn.append(f)
    
    # 拼装成表格并按重要性从高到低排序
    feat_imp = pd.DataFrame({'特征': feature_names_cn, '重要度 (占比)': importances})
    feat_imp = feat_imp.sort_values(by='重要度 (占比)', ascending=False)

    # 开始画图
    plt.figure(figsize=(10, 6))
    # 使用 seaborn 画一个漂亮的条形图
    sns.barplot(x='重要度 (占比)', y='特征', data=feat_imp, palette='magma')
    
    # 设置图表标题和标签
    plt.title('北京二手房价格决定因素分析 (随机森林特征重要度)', fontsize=16, fontweight='bold', pad=15)
    plt.xlabel('对房屋总价的影响权重', fontsize=12)
    plt.ylabel('房屋特征', fontsize=12)
    plt.grid(axis='x', linestyle='--', alpha=0.6)
    plt.tight_layout()

    # 保存这幅“高分图表”
    os.makedirs('reports', exist_ok=True)
    plot_path = 'reports/feature_importance.png'
    plt.savefig(plot_path, dpi=300)
    
    print(f"\n🎉 大功告成！超有逼格的分析图表已保存至: {plot_path}")
    print("👉 赶紧去 'reports' 文件夹打开这张图，看看北京房价到底是面积说了算，还是距离说了算！")

if __name__ == "__main__":
    main()
"""
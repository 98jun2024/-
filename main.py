"""
北京二手房数据分析与预测系统 - 总控台 (main.py)
作用：将所有分散的模块统一管理，提供交互式命令行菜单
"""

import os
import sys
import time
import subprocess

def clear_screen():
    """清屏函数，让控制台保持整洁"""
    os.system('cls' if os.name == 'nt' else 'clear')

def print_menu():
    """打印高逼格的系统主菜单"""
    clear_screen()
    print("=" * 60)
    print(" 🏠 北京邮电大学周边二手房数据分析与预测系统 🏠")
    print("=" * 60)
    print(" 🌟 核心功能模块 🌟")
    print("  [1] 🕷️ 启动数据采集 (爬虫模块)")
    print("  [2] 🗺️ 启动地图与热力图 (地理可视化模块)")
    print("  [3] 📊 启动大盘宏观分析 (市场整体价格洞察)")
    print("  [4] 📐 启动户型深度分析 (1-3居室多维对比)")
    print("  [5] 🤖 启动机器学习预测 (XGBoost 房价预测)")
    print("-" * 60)
    print("  [0] ❌ 退出系统")
    print("=" * 60)

def run_script(script_name):
    """安全地运行指定的 Python 脚本"""
    if not os.path.exists(script_name):
        print(f"\n❌ 错误: 找不到文件 '{script_name}'！")
        print("💡 请检查该文件是否与 main.py 放在同一个文件夹下。")
        input("\n按回车键返回主菜单...")
        return

    print(f"\n🚀 正在启动模块: {script_name} ...\n")
    time.sleep(1) # 假装加载一下，增加系统高级感
    
    try:
        # 使用 subprocess 运行脚本，这样各个脚本的报错不会导致主程序崩溃
        subprocess.run([sys.executable, script_name], check=True)
    except subprocess.CalledProcessError:
        print(f"\n⚠️ 模块 '{script_name}' 运行中途遇到错误或被手动中断。")
    except Exception as e:
        print(f"\n❌ 发生未知错误: {e}")
    
    print("\n" + "-" * 40)
    input("👉 模块执行完毕！按回车键返回主菜单...")

def main():
    while True:
        print_menu()
        choice = input("💡 请输入功能编号 (0-5) 并按回车: ").strip()

        if choice == '1':
            # 注意：如果你的爬虫主文件叫别的名字，请在这里修改
            run_script('run_scraper.py') # 假设你的爬虫入口叫 spider.py
        elif choice == '2':
            # 先跑数据处理，再跑热力图
            print("\n正在获取坐标...")
            run_script('mapping.py')
            print("\n正在生成热力图...")
            run_script('mapping_heatmap.py')
        elif choice == '3':
            run_script('price_analysis.py')
        elif choice == '4':
            run_script('layout_analysis.py')
        elif choice == '5':
            # 运行我们写的高级双模型PK版本
            run_script('predictiond.py') 
        elif choice == '0':
            print("\n👋 感谢使用本系统！祝大作业顺利拿满分！再见！")
            time.sleep(1)
            break
        else:
            print("\n❌ 无效的输入，请重新输入 0 到 5 之间的数字！")
            time.sleep(1.5)

if __name__ == "__main__":
    # 设置工作目录为 main.py 所在的目录，防止路径报错
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    main()
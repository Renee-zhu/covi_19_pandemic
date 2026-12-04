import sqlite3
import pandas as pd
import gradio as gr
import plotly.graph_objects as go

connection = sqlite3.connect("data/covid_19.db")
daily_report = pd.read_sql("SELECT * FROM daily_report;", con=connection)
connection.close()

fig = go.Figure( #建立地圖圖表物件
    go.Scattermap(    #建立地圖型散佈圖圖層                   
        lat=daily_report["latitude"], #緯度
        lon=daily_report["longitude"], #經度
        mode="markers", #以點狀標記呈現資料
        marker={
            "size": daily_report["confirmed"],  #圓點的大小
            "color": daily_report["confirmed"],
            "sizemin": 2,  #圓點最小尺寸
            "sizeref": daily_report["confirmed"].max() / 2500, #圓點大小的比例縮放參數
            "sizemode": "area" #使用面積模式縮放圓點
        }
    )
)
fig.update_layout( #設定地圖版面
    map_style="open-street-map",      #指定地圖底圖樣式   
    map=dict(                           
        zoom=2, #縮放程度
        center=dict(lat=0, lon=0)    #緯度, 經度
    )
)

with gr.Blocks() as demo: #建立 Gradio 網頁介面容器
    gr.Markdown("# Covid 19 Global Map") #顯示 Markdown 標題
    gr.Plot(fig) #前面建立的 Plotly 圖表 fig 放入 Gradio 介面中        

demo.launch() #啟動 Gradio 網頁應用程式
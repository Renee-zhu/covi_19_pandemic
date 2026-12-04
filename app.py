import sqlite3
import pandas as pd
import gradio as gr #互動式網頁
import plotly.graph_objects as go #互動式圖表與地圖

connection = sqlite3.connect("data/covid_19.db")
daily_report = pd.read_sql("SELECT * FROM daily_report;", con=connection)
time_series = pd.read_sql("""SELECT * FROM time_series;""", con=connection)
connection.close() #關閉資料庫連線，避免持續占用資料庫資源
total_cases = daily_report["confirmed"].sum() #加總確診數
total_deaths = daily_report["deaths"].sum() #加總死亡數
latest_time_series = time_series[time_series["reported_on"] == "2023-03-09"] #條件篩選
total_vaccinated = latest_time_series["doses_administered"].sum() #疫苗接種劑數加總
sum_confirmed_by_country = daily_report.groupby("country")["confirmed"].sum().sort_values(ascending=False)
top_confirmed = sum_confirmed_by_country.index[:30].to_list() #確診數最高的前 30 轉換成 List
time_series["reported_on"] = pd.to_datetime(time_series["reported_on"])


#建立地圖篩選函式
def filter_global_map(country_names): #使用國家名稱
    filtered_daily_report = daily_report[daily_report["country"].isin(country_names)] #篩選
    countries = filtered_daily_report["country"].values
    provinces = filtered_daily_report["province"].values
    counties = filtered_daily_report["county"].values
    confirmed = filtered_daily_report["confirmed"].values
    deaths = filtered_daily_report["deaths"].values
    information_when_hovered = [] #建立空清單,用來儲存滑鼠移到地圖圓點上時，要顯示的資訊
    for country, province, county, c, d in zip(countries, provinces, counties, confirmed, deaths):
        if county is not None: #判斷縣市是否有資料
            marker_information = [(country, province, county), c, d]
        elif province is not None: #如果沒有縣市資料，就繼續判斷省份是否存在
            marker_information = [(country, province), c, d]
        else: #如果縣市和省份都沒有資料，就執行這個區塊
            marker_information = [country, c, d]
        information_when_hovered.append(marker_information)

    fig = go.Figure( #建立全球地圖
        go.Scattermap(    #建立地圖型散佈圖圖層                   
            lat=filtered_daily_report["latitude"], #緯度
            lon=filtered_daily_report["longitude"], #經度
            customdata=information_when_hovered, #將剛才建立的滑鼠提示資訊，綁定到每個地圖圓點
            hoverinfo="text", #以文字形式呈現
            hovertemplate="Location: %{customdata[0]}<br>Confirmed: %{customdata[1]}<br>Deaths: %{customdata[2]}", #透過 %{customdata} 取得資料
            mode="markers", #以點狀標記經緯度
            marker={
                "size": filtered_daily_report["confirmed"],  #圓點的大小
                "color": filtered_daily_report["confirmed"],
                "sizemin": 2,  #圓點最小尺寸
                "sizeref": filtered_daily_report["confirmed"].max() / 2500, #圓點大小的比例縮放參數
                "sizemode": "area" #使用面積模式縮放圓點
            }
        )
    )
    fig.update_layout( #設定地圖顯示方式
        map_style="open-street-map",      #指定地圖底圖樣式   
        map=dict(                           
            zoom=2, #縮放程度
            center=dict(lat=0, lon=0)    #緯度, 經度
        )
    )
    return fig #完成呼叫函式

with gr.Blocks() as global_map_tab: #建立 Gradio 網頁介面容器
    gr.Markdown("# Covid 19 Global Map") #顯示 Markdown 標題
    with gr.Row(): #建立水平排列容器,由左至右排列
        gr.Label(f"{total_cases:,}", label="Total cases") #全球確診總數
        gr.Label(f"{total_deaths:,}", label="Total deaths")#使用千分位逗號格式化數字 / 顯示全球死亡總數
        gr.Label(f"{total_vaccinated:,}", label="Total doses administered") #全球疫苗接種劑數
    with gr.Column(): #建立垂直排列容器,由上至下排列
        countries = gr.Dropdown(choices=daily_report["country"].unique().tolist(), #建立下拉選單(選單元件)
                    label="Select countries:", #選單標題
                    multiselect=True, #允許選擇多個
                    value=top_confirmed) #預設選取 
        btn = gr.Button(value="Update")   #建立 Update 按鈕,可以手動更新
        global_map = gr.Plot() #前面建立的 Plotly 圖表 fig 放入 Gradio 介面中      
    #網頁載入時
    global_map_tab.load (fn=filter_global_map,  #指定要執行的函式
               inputs=countries,
               outputs=global_map)
    #按鈕點擊事件
    btn.click(fn=filter_global_map, 
              inputs=countries,
              outputs=global_map)



with gr.Blocks() as country_time_series_tab: #建立 Gradio 網頁介面容器
    gr.Markdown("""# Covid 19 Country Time Series""") #顯示 Markdown 標題
    with gr.Row(): #建立水平排列區塊
        country = gr.Dropdown(choices=time_series["country"].unique().tolist(), #建立國家下拉式選單
                              value="Taiwan*", #預設選項
                              label="Select a country:")
    plt_confirmed = gr.LinePlot(time_series.head(), x="reported_on", y="confirmed") #建立LinePlot折線圖
    plt_deaths = gr.LinePlot(time_series.head(), x="reported_on", y="deaths")
    plt_doses = gr.LinePlot(time_series.head(), x="reported_on", y="doses_administered")

    @gr.on(inputs=country, outputs=plt_doses) #@gr.on 設定事件監聽 / 指定事件的輸入元件 / 指定執行後要更新的圖表
    @gr.on(inputs=country, outputs=plt_deaths)
    @gr.on(inputs=country, outputs=plt_confirmed)
    def filter_time_series(country): #定義資料篩選函式
        filtered_df = time_series[time_series["country"] == country]
        return filtered_df
    country_time_series_tab.load( #設定網頁載入事件
        fn=filter_time_series, #指定要執行的函式
        inputs=country,
        outputs=plt_confirmed
    )
    country_time_series_tab.load(
            fn=filter_time_series,
            inputs=country,
            outputs=plt_deaths
        )
    country_time_series_tab.load(
            fn=filter_time_series,
            inputs=country,
            outputs=plt_doses
        )
demo = gr.TabbedInterface([global_map_tab, country_time_series_tab], ["Global Map", "Country Time Series"]) #建立分頁介面
demo.launch()

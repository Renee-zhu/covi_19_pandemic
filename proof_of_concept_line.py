import sqlite3
import pandas as pd
import gradio as gr

connection = sqlite3.connect("data/covid_19.db")
time_series = pd.read_sql("""SELECT * FROM time_series WHERE country = 'Taiwan*';""", con=connection)
connection.close()
time_series["reported_on"] = pd.to_datetime(time_series["reported_on"])

with gr.Blocks() as demo: #建立 Gradio 網頁介面容器
    gr.Markdown("""# Covid 19 Country Time Series""") #顯示 Markdown 標題
    gr.LinePlot(time_series, x="reported_on", y="confirmed")
    gr.LinePlot(time_series, x="reported_on", y="deaths")
    gr.LinePlot(time_series, x="reported_on", y="doses_administered")

    demo.launch()


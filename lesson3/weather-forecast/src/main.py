import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime

import requests


AREA_URL = "https://www.jma.go.jp/bosai/common/const/area.json"
FORECAST_URL = (
    "https://www.jma.go.jp/bosai/forecast/data/forecast/{}.json"
)

BG = "#F3E8CF"           
CARD_BG = "#FFF9E9"      
TEXT = "#254638"         
MUTED = "#88785F"       
GREEN = "#34785A"        
SNOW_BG = "#E8F1E8"     
SNOW_BORDER = "#B64035"  
BORDER = "#D8C9A9"     


def get_areas():
    """地域名と地域コードをarea.jsonから取得する"""
    response = requests.get(AREA_URL, timeout=15)
    response.raise_for_status()
    data = response.json()

   
    return {
        area["name"]: code
        for code, area in data["offices"].items()
    }


def format_date(value):
    """日時を「12/15（月）」の形式にする"""
    date = datetime.fromisoformat(value.replace("Z", "+00:00"))
    weekdays = "月火水木金土日"
    return f"{date.month}/{date.day}（{weekdays[date.weekday()]}）"


def get_forecast(area_code):
    """選択した地域の天気予報を取得する"""
    url = FORECAST_URL.format(area_code)
    response = requests.get(url, timeout=15)
    response.raise_for_status()
    reports = response.json()


    for report in reports:
        for series in report.get("timeSeries", []):
            times = series.get("timeDefines", [])

            for area in series.get("areas", []):
                weathers = area.get("weathers")

                if not weathers:
                    continue

                forecasts = []

                for index, weather in enumerate(weathers):
                    if index >= len(times):
                        continue

                    forecasts.append({
                        "date": format_date(times[index]),
                        "weather": weather,
                    })

                if forecasts:
                    return forecasts[:3]

    return []


def weather_icon(weather):
    """天気の文章に合わせてアイコンを返す"""
    if "雷" in weather:
        return "⛈"
    if "雪" in weather:
        return "❄"
    if "雨" in weather:
        return "☂"
    if "曇" in weather or "くもり" in weather:
        return "☁"
    if "晴" in weather:
        return "☀"

    
    return "☁"


def clear_cards():
    """表示中の天気カードを削除する"""
    for widget in cards_frame.winfo_children():
        widget.destroy()


def show_forecast(event=None):
    """選択された地域の予報をカードで表示する"""
    area_name = area_combo.get()

    if not area_name:
        return

    clear_cards()
    status_label.config(text="予報を取得しています…", fg=MUTED)
    root.update_idletasks()

    try:
        forecasts = get_forecast(areas[area_name])

        if not forecasts:
            status_label.config(
                text="予報データが見つかりませんでした。",
                fg=SNOW_BORDER,
            )
            return

        status_label.config(
            text=f"{area_name}の天気予報",
            fg=TEXT,
        )

        for column, item in enumerate(forecasts):
            weather = item["weather"]
            has_snow = "雪" in weather

            card_bg = SNOW_BG if has_snow else CARD_BG
            card_border = SNOW_BORDER if has_snow else BORDER

            card = tk.Frame(
                cards_frame,
                bg=card_bg,
                highlightbackground=card_border,
                highlightthickness=2 if has_snow else 1,
                padx=18,
                pady=18,
            )
            card.grid(
                row=0,
                column=column,
                padx=8,
                pady=8,
                sticky="nsew",
            )
            cards_frame.columnconfigure(column, weight=1)

            tk.Label(
                card,
                text=item["date"],
                bg=card_bg,
                fg=MUTED,
                font=("Helvetica", 13, "bold"),
            ).pack(anchor="w")

            tk.Label(
                card,
                text=weather_icon(weather),
                bg=card_bg,
                fg=GREEN,
                font=("Helvetica", 42),
            ).pack(pady=(12, 6))

            tk.Label(
                card,
                text=weather,
                bg=card_bg,
                fg=TEXT,
                font=("Helvetica", 15, "bold"),
                wraplength=180,
                justify="center",
            ).pack(fill="x")

            
            if has_snow:
                tk.Label(
                    card,
                    text="❄ 雪の予報",
                    bg=SNOW_BORDER,
                    fg="white",
                    font=("Helvetica", 11, "bold"),
                    padx=8,
                    pady=4,
                ).pack(anchor="w", pady=(12, 0))

    except requests.RequestException as error:
        status_label.config(
            text="予報を取得できませんでした。",
            fg=SNOW_BORDER,
        )
        messagebox.showerror(
            "通信エラー",
            f"気象庁の予報を取得できませんでした。\n{error}",
        )

    except (KeyError, ValueError) as error:
        status_label.config(
            text="予報データを読み取れませんでした。",
            fg=SNOW_BORDER,
        )
        messagebox.showerror(
            "データエラー",
            f"予報データを読み取れませんでした。\n{error}",
        )


def main():
    global root
    global area_combo
    global cards_frame
    global status_label
    global areas

    root = tk.Tk()
    root.title("きょうの天気")
    root.geometry("760x430")
    root.minsize(600, 380)
    root.configure(bg=BG)

    style = ttk.Style()
    style.configure(
        "TCombobox",
        padding=8,
        font=("Helvetica", 13),
    )

    header = tk.Frame(root, bg=BG)
    header.pack(fill="x", padx=30, pady=(26, 16))

    tk.Label(
        header,
        text="きょうの天気",
        bg=BG,
        fg=TEXT,
        font=("Helvetica", 24, "bold"),
    ).pack(anchor="w")

    tk.Label(
        header,
        text="地域を選ぶと、天気予報を表示します",
        bg=BG,
        fg=MUTED,
        font=("Helvetica", 12),
    ).pack(anchor="w", pady=(5, 0))


    selector = tk.Frame(root, bg=BG)
    selector.pack(fill="x", padx=30, pady=8)

    tk.Label(
        selector,
        text="地域",
        bg=BG,
        fg=TEXT,
        font=("Helvetica", 12, "bold"),
    ).pack(side="left", padx=(0, 12))

    try:
        areas = get_areas()
    except requests.RequestException as error:
        messagebox.showerror(
            "通信エラー",
            f"地域一覧を取得できませんでした。\n{error}",
        )
        root.destroy()
        return

    area_combo = ttk.Combobox(
        selector,
        values=list(areas.keys()),
        state="readonly",
        width=24,
    )
    area_combo.pack(side="left")
    area_combo.bind("<<ComboboxSelected>>", show_forecast)

    ttk.Button(
        selector,
        text="天気を見る",
        command=show_forecast,
    ).pack(side="left", padx=10)

    # 予報の見出し
    status_label = tk.Label(
        root,
        text="",
        bg=BG,
        fg=MUTED,
        font=("Helvetica", 13),
    )
    status_label.pack(anchor="w", padx=30, pady=(18, 2))

    cards_frame = tk.Frame(root, bg=BG)
    cards_frame.pack(fill="both", expand=True, padx=22, pady=8)

    tk.Label(
        root,
        text="予報データ：気象庁",
        bg=BG,
        fg=MUTED,
        font=("Helvetica", 10),
    ).pack(anchor="e", padx=30, pady=(0, 16))


    if "東京都" in areas:
        area_combo.set("東京都")
    elif areas:
        area_combo.current(0)

    if area_combo.get():
        show_forecast()

    root.mainloop()


if __name__ == "__main__":
    main()
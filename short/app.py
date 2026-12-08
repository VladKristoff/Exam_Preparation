import os
from datetime import date
from tkinter import *
from tkinter import messagebox
from database import db_manager

def calc_days(start_date, end_date, status, today):
    if status == "Готова к выдаче" and end_date:
        return (end_date - start_date).days
    return (today - start_date).days


def load_image(path):
    try:
        return PhotoImage(file=path)
    except Exception:
        return None


def set_background(widget, color):
    widget.config(bg=color)
    for child in widget.winfo_children():
        set_background(child, color)


def bind_click(widget, action):
    widget.bind("<Button-1>", action)
    for child in widget.winfo_children():
        bind_click(child, action)


class MainApp:
    def __init__(self, root):
        self.root = root
        self.root.title("ТехноСервис — Список заявок на ремонт")
        self.root.geometry("1000x700")
        self.root.configure(bg="#FFFFFF")

        self.images = []
        self.card_frames = {}
        self.card_colors = {}
        self.selected_request_id = None

        # --- ИКОНКА (можно закомментировать) ---
        icon = load_image("photos/icon.png")
        if icon:
            self.images.append(icon)
            self.root.iconphoto(True, icon)
        # --- конец иконки ---

        self.create_widgets()

    def create_widgets(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        self.card_frames = {}
        self.card_colors = {}
        self.selected_request_id = None

        header = Frame(self.root, bg="#1F6FB5")
        header.pack(fill="x", side="top")

        # --- ЛОГОТИП (можно закомментировать) ---
        logo = load_image("photos/logo.png")
        if logo:
            self.images.append(logo)
            Label(header, image=logo, bg="#1F6FB5").pack(side="left", padx=10, pady=5)
        # --- конец логотипа ---

        Label(header, text="ТехноСервис — заявки", font=("Segoe UI", 16, "bold"),
              bg="#1F6FB5", fg="white").pack(side="left", padx=10)
        self.selected_label = Label(header, text="Заявка не выбрана", font=("Segoe UI", 10),
                                    bg="#1F6FB5", fg="white")
        self.selected_label.pack(side="right", padx=10)

        canvas = Canvas(self.root, bg="#FFFFFF", highlightthickness=0)
        scroll = Scrollbar(self.root, command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        canvas.pack(side="left", fill="both", expand=True)

        list_frame = Frame(canvas, bg="#FFFFFF")
        window_id = canvas.create_window((0, 0), window=list_frame, anchor="nw")
        canvas.bind("<Configure>", lambda event: canvas.itemconfig(window_id, width=event.width))
        list_frame.bind("<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.bind_all("<MouseWheel>", lambda event: canvas.yview_scroll(-1 * (event.delta // 120), "units"))
        canvas.bind_all("<Button-4>", lambda event: canvas.yview_scroll(-1, "units"))
        canvas.bind_all("<Button-5>", lambda event: canvas.yview_scroll(1, "units"))

        self.fill_cards(list_frame)

    def fill_cards(self, parent):
        try:
            requests = db_manager.get_requests()
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось загрузить заявки:\n{e}")
            return
        today = date.today()
        for request in requests:
            self.create_card(parent, request, today)

    def create_card(self, parent, request, today):
        (request_id, device_type, model, problem, status, start_date,
         end_date, master_id, master_name, client_name, comments) = request

        days = calc_days(start_date, end_date, status, today)
        color = "#FFC9C9" if master_id is None and status == "Новая заявка" else "#FFFFFF"
        status_text = status
        if days > 30:
            status_text = f"{status} (Просрочена)"
        end_text = end_date.strftime("%d.%m.%Y") if end_date else "В работе"

        card = Frame(parent, relief="solid", bd=1, bg=color, cursor="hand2")
        card.pack(fill="x", padx=10, pady=6)

        # --- ФОТО ЗАЯВКИ (можно закомментировать) ---
        photo = load_image(os.path.join("photos", f"{request_id}.png"))
        if photo:
            self.images.append(photo)
            Label(card, image=photo, bg=color).pack(side="left", padx=8, pady=8)
        # --- конец фото ---

        info = Frame(card, bg=color)
        info.pack(side="left", fill="both", expand=True, padx=8, pady=6)
        Label(info, text=f"{device_type} | {model}", font=("Segoe UI", 11, "bold"), bg=color).pack(anchor="w")
        Label(info, text=f"Проблема: {problem}", font=("Segoe UI", 10), bg=color).pack(anchor="w")
        Label(info, text=f"Статус: {status_text}", font=("Segoe UI", 10), bg=color).pack(anchor="w")
        Label(info, text=f"Подана: {start_date:%d.%m.%Y}   Завершена: {end_text}",
              font=("Segoe UI", 10), bg=color).pack(anchor="w")
        Label(info, text=f"Мастер: {master_name or 'Мастер не назначен'}", font=("Segoe UI", 10), bg=color).pack(anchor="w")
        Label(info, text=f"Клиент: {client_name}", font=("Segoe UI", 10), bg=color).pack(anchor="w")
        if comments:
            Label(info, text=f"Комментарии: {comments}", font=("Segoe UI", 10), bg=color).pack(anchor="w")

        Label(card, text=f"{days} дн.", font=("Segoe UI", 16), bg=color).pack(side="right", padx=20)

        self.card_frames[request_id] = card
        self.card_colors[request_id] = color
        click_action = lambda event, r_id=request_id: self.select_request(r_id)
        bind_click(card, click_action)

    def select_request(self, request_id):
        if self.selected_request_id in self.card_frames:
            old_frame = self.card_frames[self.selected_request_id]
            set_background(old_frame, self.card_colors[self.selected_request_id])

        set_background(self.card_frames[request_id], "#BFD9F2")
        self.selected_request_id = request_id
        self.selected_label.config(text=f"Выбрана заявка № {request_id}")
"""
模块5: AI化学智能问答
功能：DeepSeek API调用、多轮对话、快捷问题按钮
"""
import tkinter as tk
from tkinter import ttk, messagebox
import threading
import json
import os

# 尝试导入requests，如果没有则使用urllib
try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False
    import urllib.request
    import urllib.error


# API配置
API_URL = "https://api.deepseek.com/chat/completions"
DEFAULT_MODEL = "deepseek-chat"

# 系统提示词
SYSTEM_PROMPT = """你是一名专业的初中化学教师助手，擅长用通俗易懂的方式解答初中化学问题。回答要符合初中化学课程标准，确保科学准确。回答时请注意：
1. 语言简洁明了，适合初中生理解
2. 化学方程式要配平正确
3. 涉及危险操作时务必提醒安全注意事项
4. 可以适当使用类比帮助理解抽象概念
5. 重要知识点用【】标注"""

# 快捷问题
QUICK_QUESTIONS = [
    "什么是化学变化？",
    "如何配平方程式？",
    "常见酸碱指示剂有哪些？",
    "什么是氧化反应？",
    "摩尔质量怎么计算？",
    "质量守恒定律是什么？",
    "常见气体的实验室制法？",
    "酸碱中和反应的特点？",
]


class AITutorModule(ttk.Frame):
    """AI化学智能问答模块"""

    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.messages = []  # 对话历史
        self.setup_ui()

    def setup_ui(self):
        """设置界面"""
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # ===== 顶部：API设置 =====
        api_frame = ttk.LabelFrame(self, text="API 设置", padding=8)
        api_frame.grid(row=0, column=0, sticky="ew", padx=10, pady=(10, 5))
        api_frame.columnconfigure(1, weight=1)

        ttk.Label(api_frame, text="DeepSeek API密钥：").grid(row=0, column=0, sticky="w")
        self.api_key_var = tk.StringVar()
        self.api_key_entry = ttk.Entry(api_frame, textvariable=self.api_key_var,
                                        show="*", font=("Consolas", 10), width=50)
        self.api_key_entry.grid(row=0, column=1, sticky="ew", padx=5)

        # 尝试加载保存的API密钥
        self.load_saved_api_key()

        ttk.Button(api_frame, text="💾 保存密钥", command=self.save_api_key).grid(row=0, column=2, padx=5)

        ttk.Label(api_frame, text="模型：", font=("Microsoft YaHei", 9)).grid(row=1, column=0, sticky="w", pady=(5, 0))
        self.model_var = tk.StringVar(value=DEFAULT_MODEL)
        model_combo = ttk.Combobox(api_frame, textvariable=self.model_var,
                                    values=["deepseek-chat", "deepseek-reasoner"],
                                    state="readonly", width=25)
        model_combo.grid(row=1, column=1, sticky="w", padx=5, pady=(5, 0))

        # ===== 快捷问题 =====
        quick_frame = ttk.LabelFrame(self, text="快捷问题", padding=5)
        quick_frame.grid(row=1, column=0, sticky="ew", padx=10, pady=5)

        for i, q in enumerate(QUICK_QUESTIONS):
            row = i // 4
            col = i % 4
            ttk.Button(quick_frame, text=q, width=22,
                      command=lambda x=q: self.send_quick_question(x)).grid(
                row=row, column=col, padx=3, pady=2)

        # ===== 对话显示区 =====
        chat_frame = ttk.Frame(self)
        chat_frame.grid(row=2, column=0, sticky="nsew", padx=10, pady=5)
        chat_frame.columnconfigure(0, weight=1)
        chat_frame.rowconfigure(0, weight=1)

        # 滚动条
        scroll_y = ttk.Scrollbar(chat_frame, orient=tk.VERTICAL)
        scroll_y.grid(row=0, column=1, sticky="ns")

        self.chat_display = tk.Text(chat_frame, font=("Microsoft YaHei", 11),
                                     wrap=tk.WORD, yscrollcommand=scroll_y.set,
                                     bg="#fafafa", padx=10, pady=10)
        self.chat_display.grid(row=0, column=0, sticky="nsew")
        scroll_y.config(command=self.chat_display.yview)

        # 配置标签样式
        self.chat_display.tag_configure("user", foreground="#1565c0", font=("Microsoft YaHei", 11, "bold"))
        self.chat_display.tag_configure("ai_label", foreground="#2e7d32", font=("Microsoft YaHei", 10, "bold"))
        self.chat_display.tag_configure("ai_content", foreground="#333", font=("Microsoft YaHei", 11))
        self.chat_display.tag_configure("ai_note", foreground="#888", font=("Microsoft YaHei", 9))
        self.chat_display.tag_configure("error", foreground="#c62828", font=("Microsoft YaHei", 11))
        self.chat_display.tag_configure("highlight", foreground="#e65100", font=("Microsoft YaHei", 11, "bold"))
        self.chat_display.tag_configure("formula", font=("Consolas", 11), foreground="#4a148c")
        self.chat_display.tag_configure("separator", foreground="#ccc")

        # 初始欢迎消息
        self.show_welcome_message()

        # ===== 底部输入区 =====
        input_frame = ttk.Frame(self)
        input_frame.grid(row=3, column=0, sticky="ew", padx=10, pady=5)
        input_frame.columnconfigure(0, weight=1)

        self.question_var = tk.StringVar()
        self.question_entry = ttk.Entry(input_frame, textvariable=self.question_var,
                                         font=("Microsoft YaHei", 11))
        self.question_entry.grid(row=0, column=0, sticky="ew", padx=(0, 5))
        self.question_entry.bind("<Return>", lambda e: self.send_question())

        self.send_btn = ttk.Button(input_frame, text="发送", command=self.send_question)
        self.send_btn.grid(row=0, column=1)

        ttk.Button(input_frame, text="🗑️ 清空对话", command=self.clear_chat).grid(row=0, column=2, padx=5)
        ttk.Button(input_frame, text="📋 复制回答", command=self.copy_last_response).grid(row=0, column=3, padx=5)

        # 状态栏
        self.status_label = ttk.Label(self, text="就绪 - 请输入API密钥并提问",
                                       font=("Microsoft YaHei", 9), foreground="#666")
        self.status_label.grid(row=4, column=0, sticky="w", padx=10, pady=(0, 5))

    def show_welcome_message(self):
        """显示欢迎消息"""
        welcome = """👋 欢迎使用智学化学AI问答！

我是您的初中化学AI助手，可以为您解答：
• 化学概念和原理
• 化学方程式配平
• 化学计算方法
• 实验操作和安全问题
• 元素性质和周期表知识

【使用说明】
1. 在上方输入您的DeepSeek API密钥
2. 点击"保存密钥"按钮
3. 在下方输入框中输入您的问题，或点击快捷问题按钮
4. 支持多轮对话，AI会记住对话上下文

⚠️ 注意：AI生成的内容仅供参考，请以教材和教师讲解为准。
"""
        self.chat_display.insert(tk.END, welcome)
        self.chat_display.config(state=tk.DISABLED)

    def load_saved_api_key(self):
        """加载保存的API密钥"""
        try:
            config_path = os.path.join(os.path.expanduser("~"), ".chemistry_ai_tutor_config.json")
            if os.path.exists(config_path):
                with open(config_path, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    self.api_key_var.set(config.get('api_key', ''))
        except Exception:
            pass

    def save_api_key(self):
        """保存API密钥"""
        try:
            config_path = os.path.join(os.path.expanduser("~"), ".chemistry_ai_tutor_config.json")
            config = {'api_key': self.api_key_var.get()}
            with open(config_path, 'w', encoding='utf-8') as f:
                json.dump(config, f)
            messagebox.showinfo("成功", "API密钥已保存")
        except Exception as e:
            messagebox.showerror("错误", f"保存失败: {e}")

    def send_quick_question(self, question):
        """发送快捷问题"""
        self.question_var.set(question)
        self.send_question()

    def send_question(self):
        """发送问题"""
        question = self.question_var.get().strip()
        if not question:
            return

        api_key = self.api_key_var.get().strip()
        if not api_key:
            messagebox.showwarning("提示", "请先输入DeepSeek API密钥")
            return

        # 清空输入框
        self.question_var.set("")

        # 显示用户问题
        self.append_user_message(question)

        # 添加到对话历史
        self.messages.append({"role": "user", "content": question})

        # 显示"AI思考中"
        self.status_label.config(text="AI正在思考...", foreground="#ff9800")
        self.send_btn.config(state=tk.DISABLED)

        # 在后台线程中调用API
        thread = threading.Thread(target=self.call_api, args=(api_key,))
        thread.daemon = True
        thread.start()

    def call_api(self, api_key):
        """调用DeepSeek API"""
        try:
            model = self.model_var.get()

            # 构建请求体
            request_messages = [
                {"role": "system", "content": SYSTEM_PROMPT}
            ]
            request_messages.extend(self.messages)

            request_data = {
                "model": model,
                "messages": request_messages,
                "temperature": 0.7,
                "max_tokens": 2000
            }

            if HAS_REQUESTS:
                headers = {
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {api_key}"
                }
                response = requests.post(API_URL, headers=headers, json=request_data, timeout=60)
                response.raise_for_status()
                result = response.json()
            else:
                # 使用urllib
                req = urllib.request.Request(
                    API_URL,
                    data=json.dumps(request_data).encode('utf-8'),
                    headers={
                        "Content-Type": "application/json",
                        "Authorization": f"Bearer {api_key}"
                    },
                    method="POST"
                )
                with urllib.request.urlopen(req, timeout=60) as resp:
                    result = json.loads(resp.read().decode('utf-8'))

            # 提取AI回答
            ai_message = result['choices'][0]['message']['content']

            # 添加到对话历史
            self.messages.append({"role": "assistant", "content": ai_message})

            # 在主线程中更新UI
            self.after(0, lambda: self.append_ai_message(ai_message))
            self.after(0, lambda: self.status_label.config(text="就绪", foreground="#666"))

        except Exception as e:
            error_msg = str(e)
            if "401" in error_msg:
                error_msg = "API密钥无效，请检查后重试"
            elif "403" in error_msg:
                error_msg = "API密钥没有权限，请检查密钥状态"
            elif "429" in error_msg:
                error_msg = "请求过于频繁，请稍后再试"
            elif "Connection" in error_msg or "Timeout" in error_msg:
                error_msg = "网络连接失败，请检查网络连接"

            self.after(0, lambda: self.append_error_message(f"API调用失败: {error_msg}"))
            self.after(0, lambda: self.status_label.config(text="请求失败", foreground="#c62828"))
        finally:
            self.after(0, lambda: self.send_btn.config(state=tk.NORMAL))

    def append_user_message(self, message):
        """添加用户消息到显示区"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"\n{'─' * 60}\n", "separator")
        self.chat_display.insert(tk.END, f"👤 你：\n", "user")
        self.chat_display.insert(tk.END, f"{message}\n")
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)

    def append_ai_message(self, message):
        """添加AI消息到显示区"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"\n", "ai_label")
        self.chat_display.insert(tk.END, f"🤖 AI助手：\n", "ai_label")

        # 处理高亮标记
        lines = message.split('\n')
        for line in lines:
            if line.strip().startswith('【') and '】' in line:
                # 高亮内容
                parts = line.split('】', 1)
                prefix = parts[0] + '】'
                rest = parts[1] if len(parts) > 1 else ''
                self.chat_display.insert(tk.END, f"{prefix}", "highlight")
                self.chat_display.insert(tk.END, f"{rest}\n", "ai_content")
            else:
                self.chat_display.insert(tk.END, f"{line}\n", "ai_content")

        self.chat_display.insert(tk.END, f"\n[以上内容由AI生成，仅供参考]\n", "ai_note")
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)

    def append_error_message(self, message):
        """添加错误消息"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.insert(tk.END, f"\n❌ ", "error")
        self.chat_display.insert(tk.END, f"{message}\n", "error")
        self.chat_display.see(tk.END)
        self.chat_display.config(state=tk.DISABLED)

    def clear_chat(self):
        """清空对话"""
        self.chat_display.config(state=tk.NORMAL)
        self.chat_display.delete("1.0", tk.END)
        self.messages = []
        self.chat_display.config(state=tk.DISABLED)
        self.show_welcome_message()

    def copy_last_response(self):
        """复制最后一条AI回答"""
        if not self.messages:
            messagebox.showinfo("提示", "没有可复制的内容")
            return

        # 找到最后一条AI回复
        for msg in reversed(self.messages):
            if msg['role'] == 'assistant':
                self.clipboard_clear()
                self.clipboard_append(msg['content'])
                self.status_label.config(text="已复制到剪贴板", foreground="#2e7d32")
                self.after(3000, lambda: self.status_label.config(text="就绪", foreground="#666"))
                return

        messagebox.showinfo("提示", "没有找到AI的回答")

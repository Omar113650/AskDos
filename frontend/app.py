import gradio as gr
import requests

API_BASE = "http://127.0.0.1:8000/api"

def upload_files(files):
    if not files:
        return "لم يتم رفع أي ملفات"
    
    files_list = [("files", (f.name, open(f.name, "rb"), "application/octet-stream")) for f in files]
    try:
        r = requests.post(f"{API_BASE}/upload/", files=files_list)
        if r.status_code == 200:
            return f"تم رفع: {', '.join([f.name for f in files])}"
        else:
            return f"خطأ: {r.text}"
    except Exception as e:
        return f"فشل الرفع: {str(e)}"


def ask(question, history):
    if not question or not question.strip():
        return history, ""
    
    try:
        r = requests.post(f"{API_BASE}/ask/", json={"question": question})
        r.raise_for_status()
        data = r.json()
        
        answer = data.get("answer", "لا يوجد رد متاح")
        sources = data.get("sources", [])
        
        sources_text = ""
        if sources:
            sources_text = "\n\n**المصادر:**\n" + "\n".join(
                f"- {s.get('file', 'غير معروف')} (صفحة {s.get('page', '?')})"
                for s in sources
            )
        
        full_response = f"**الإجابة:**\n{answer}{sources_text}"

        # ← التنسيق الصحيح اللي Gradio بيطلبه دلوقتي: list of dicts
        new_history = history + [
            {"role": "user", "content": question},
            {"role": "assistant", "content": full_response}
        ]

        return new_history, ""
    
    except Exception as e:
        error_msg = f"حدث خطأ: {str(e)}"
        new_history = history + [
            {"role": "user", "content": question},
            {"role": "assistant", "content": error_msg}
        ]
        return new_history, ""


def get_summary():
    try:
        r = requests.post(f"{API_BASE}/summary/")
        r.raise_for_status()
        data = r.json()
        return data.get("summary", "لا يوجد ملخص متاح")
    except Exception as e:
        return f"خطأ أثناء جلب الملخص: {str(e)}"


with gr.Blocks(title="مساعد العقود الذكي") as demo:
    gr.Markdown("# مساعد ذكي لتلخيص وتحليل العقود والوثائق")
    
    with gr.Row():
        with gr.Column(scale=1):
            file_input = gr.File(
                file_count="multiple",
                label="ارفع PDF, DOCX, TXT, CSV"
            )
            upload_btn = gr.Button("رفع الملفات")
            status = gr.Textbox(label="حالة الرفع", interactive=False)
        
        with gr.Column(scale=3):
            # بدون أي باراميترات إضافية غير مدعومة
            chatbot = gr.Chatbot(height=500)
            msg = gr.Textbox(
                label="اكتب سؤالك هنا...",
                placeholder="مثال: ما هي الالتزامات الرئيسية للطرف الأول؟"
            )
            with gr.Row():
                send_btn = gr.Button("إرسال")
                summary_btn = gr.Button("تلخيص شامل للوثائق")
            summary_output = gr.Markdown(label="الملخص الشامل")

    upload_btn.click(upload_files, inputs=file_input, outputs=status)
    msg.submit(ask, inputs=[msg, chatbot], outputs=[chatbot, msg])
    send_btn.click(ask, inputs=[msg, chatbot], outputs=[chatbot, msg])
    summary_btn.click(get_summary, inputs=None, outputs=summary_output)

demo.launch(
    server_name="0.0.0.0",
    server_port=7860
)
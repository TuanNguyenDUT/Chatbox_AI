from django.shortcuts import render, redirect
from django.http import HttpResponse
from .models import UserAccount
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import requests
import json
import logging
from openai import OpenAI


logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

def register_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        if UserAccount.objects.filter(username=username).exists():
            return HttpResponse("Tên đăng nhập đã tồn tại!")

        UserAccount.objects.create(username=username, password=password)
        return redirect('login')  # Sau khi đăng ký thì quay về trang đăng nhập

    return render(request, "app/register.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")

        try:
            user = UserAccount.objects.get(username=username, password=password)
            # ✅ Lưu session để biết người dùng đã đăng nhập
            request.session['username'] = user.username
            return redirect('home')  # Chuyển hướng về trang chủ
        except UserAccount.DoesNotExist:
            return HttpResponse("Sai tên đăng nhập hoặc mật khẩu!")

    return render(request, "app/login.html")


def home_view(request):
    username = request.session.get('username')
    if not username:
        return redirect('login')  # Nếu chưa đăng nhập thì quay lại đăng nhập
    return render(request, "app/home.html", {'username': username})

@csrf_exempt
def chat_view(request):
    if request.method == 'POST':
        user_message = request.POST.get('message', '').strip()
        logger.debug(f"Tin nhắn người dùng: {user_message}")
        
        if not user_message:
            logger.warning("Tin nhắn rỗng")
            return JsonResponse({'response': 'Vui lòng nhập tin nhắn!'}, status=400)

        try:
            # Khởi tạo client OpenAI với base URL và API key
            client = OpenAI(
                base_url="http://localhost:11434/v1",
                api_key="ollama"
            )
            
            # Gửi yêu cầu đến mô hình Gemma2:9b
            response = client.chat.completions.create(
                model="gemma3:1b",
                messages=[
                    {"role": "user", "content": user_message}
                ],
                timeout=30  # Thêm timeout để tránh treo
            )
            
            # Lấy phản hồi
            ai_response = response.choices[0].message.content
            logger.debug(f"Phản hồi từ Ollama: {ai_response}")
            return JsonResponse({'response': ai_response})
        
        except Exception as e:
            logger.error(f"Lỗi khi gọi Ollama: {str(e)}")
            return JsonResponse({'response': f'Lỗi: Không thể kết nối với Ollama - {str(e)}'}, status=500)
    
    # Kiểm tra đăng nhập
    username = request.session.get('username')
    if not username:
        logger.debug("Chưa đăng nhập, chuyển hướng về login")
        return redirect('login')
    
    logger.debug("Render giao diện chatbox.html")
    return render(request, 'app/chatbox.html', {'username': username})
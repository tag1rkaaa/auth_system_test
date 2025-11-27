from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

def home(request):
    return JsonResponse({
        'message': 'Auth System API', 
        'endpoints': {
            'register': '/api/register/'
        }
    })

@csrf_exempt
def register(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            print("Получены данные:", data)
            
            return JsonResponse({
                'status': 'success', 
                'message': 'Пользователь зарегистрирован',
                'received_data': data
            })
        except json.JSONDecodeError:
            return JsonResponse({'status': 'error', 'message': 'Invalid JSON'})
        except Exception as e:
            return JsonResponse({'status': 'error', 'message': str(e)})
    
    return JsonResponse({'status': 'error', 'message': 'Only POST method allowed'})
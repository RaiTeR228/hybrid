# udp - собирает инфу пк и отправляет серверу
# tcp - ток текст, хотел через нейронку заюзать эт

import time
import psutil
import threading
import socket
import json
import platform
import os

system_status_json_pc = []
name_json_file = 'client-data.json'

def conn_tcp_server():
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect(('127.0.0.1', 2)) 
    text = "tcp"
    client_socket.send(text.encode())
    data = client_socket.recv(1024) 
    print(f"Сервер отправил данные: {data.decode()}")
    
    client_socket.close()


def conn_udp_server():
    """Подключение к UDP серверу и отправка JSON данных"""
    try:
        client = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        
        # Собираем актуальные данные
        info_pc()
        
        # Читаем JSON файл
        with open(name_json_file, 'r', encoding='utf-8') as file:
            json_data = json.load(file)
        
        # Создаем сообщение для UDP
        message = {
            'type': 'system_info',
            'protocol': 'udp',
            'data': json_data,
            'timestamp': time.time()
        }
        
        # Отправляем данные
        data_to_send = json.dumps(message, ensure_ascii=False)
        client.sendto(data_to_send.encode('utf-8'), ('127.0.0.1', 1))
        
        # Получаем ответ (UDP может не получить ответ, зависит от сервера)
        try:
            client.settimeout(5)  # Таймаут 5 секунд
            data, server_addr = client.recvfrom(4096)
            print(f"UDP | Сервер ответил: {data.decode()}")
        except socket.timeout:
            print("UDP | Сервер не ответил (таймаут)")
        
        client.close()
        
    except Exception as e:
        print(f"UDP | Ошибка подключения: {e}")
    # sacha898722@gmail.com

def info_pc():
    global system_status_json_pc

    name_pc = socket.gethostname()
    system = {
        'name_pc':os.getlogin(),
        'ip':socket.gethostname(),
        'local_ip':socket.gethostbyname(name_pc),
        'cpu':{
            'cpu_stat':psutil.cpu_stats(),
            'name_cpu': platform.processor(),
            'core': psutil.cpu_count()
        },
        'memory':psutil.virtual_memory(),

        'disk':{
            'disk': psutil.disk_usage("/"),
        },
        

        'system':{
            'платформа': platform.platform(),
            'version': platform.version(),
            'reliz': platform.release(),
            'system_pc': platform.system()
            },
    }

    system_status_json_pc = system

    with open(name_json_file, 'w', encoding='utf-8') as file:
        json.dump(system, file, ensure_ascii=False, indent=4)

def send_info(): 
    with open(name_json_file, 'r',encoding='utf-8') as file:
        data = json.load(file)

# info_pc()
if __name__ == "__main__":
    # info_pc()
    conn_tcp_server()
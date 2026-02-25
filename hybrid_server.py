# в tcp должно было быть запрос на нейронку, которая развернута на сервер, но иза проца она не запустиласть
# поэтому просто текст отправляется

import socket
import threading
import time
import json
import psutil
from colored import cprint

data_udp_json = []

class Server_na_soskax():
    def __init__(self, udp_port=1, tcp_port=2, host='127.0.0.1'):
        self.udp_port = udp_port
        self.tcp_port = tcp_port
        self.host = host
    
    def create_tcp_server_json(self):
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            server_address = (self.host, self.tcp_port)
            server.bind(server_address)
            server.listen(5)
            
            print(f"TCP | Сервер запущен на {server_address}")

            while True:
                try:
                    server.settimeout(1.0) 
                    client_sock, client_addr = server.accept()
                    
                    client_thread = threading.Thread(
                        target=self.handle_client_json,
                        args=(client_sock, client_addr)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    
                    print(f"TCP | Активных подключений: {threading.active_count() - 1}")
                except socket.timeout:
                    continue
        except KeyboardInterrupt:
            print("TCP | Завершение работы сервера...")
        except Exception as e:
            print(f"TCP | Ошибка: {e}")
        finally:
            server.close()

    def create_tcp_server(self):
        try:
            server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            
            server_address = (self.host, self.tcp_port)
            server.bind(server_address)
            server.listen(5)

            print(f"TCP | Сервер запущен на {server_address}")

            while True:
                try:
                    server.settimeout(1.0) 
                    client_sock, client_addr = server.accept()
                    
                    client_thread = threading.Thread(
                        target=self.handle_client_tcp,
                        args=(client_sock, client_addr)
                    )
                    client_thread.daemon = True
                    client_thread.start()
                    # response = f"UDP ответ: {client_sock.decode('utf-8')}"
                    # server.sendto(response.encode('utf-8'), client_addr)
                    
                    print(f"TCP | Активных подключений: {threading.active_count() - 1}")
                except socket.timeout:
                    continue
        except KeyboardInterrupt:
            print("TCP | Завершение работы сервера...")
        except Exception as e:
            print(f"TCP | Ошибка: {e}")
        finally:
            server.close()

    def create_udp_server(self):
        try:   
            server = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            
            server_address = (self.host, self.udp_port) 
            server.bind(server_address)

            print(f"UDP | Сервер запущен на {server_address}")

            while True:
                try:
                    server.settimeout(1.0)
                    data, client_addr = server.recvfrom(4096) 

                    json_data = json.loads(data.decode('utf-8'))
                    cprint(f"UDP | Получено от {client_addr}: {json_data}\n", "green")

                    with open('server_client.json', 'w', encoding='utf-8') as file:
                        json.dump(json_data, file, ensure_ascii=False, indent=4)
                    
                    response = f"UDP ответ: JSON данные получены"
                    server.sendto(response.encode('utf-8'), client_addr)
                    
                except socket.timeout:
                    continue
                # except json.JSONDecodeError as e:
                #     cprint(f"UDP | Ошибка парсинга JSON: {e}", "red")
                #     cprint(f"UDP | Получен текст: {data.decode('utf-8')}\n", "yellow")
                    
                    # with open('server_client.json', 'w', encoding='utf-8') as file:
                    #     json.dump(data.decode('utf-8'), file, ensure_ascii=False, indent=4)
                    
                    # response = f"UDP ответ: {data.decode('utf-8')}"
                    # server.sendto(response.encode('utf-8'), client_addr)
                except Exception as e:
                    cprint(f"UDP | Ошибка: {e}", "red")
                    
        except KeyboardInterrupt:
            print("UDP | Завершение работы сервера...")
        except Exception as e:
            cprint(f"UDP | Ошибка: {e}", "red")
        finally:
            server.close()
    
    def start_server(self):
        tcp_thread = threading.Thread(target=self.create_tcp_server)
        tcp_thread.daemon = True
        tcp_thread.start()
        udp_thread = threading.Thread(target=self.create_udp_server)
        udp_thread.daemon = True
        udp_thread.start()
        
        print("Серверы запущены. Нажмите Ctrl+C для остановки.")
        
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            print("\nОстановка серверов...")

    def handle_client_tcp(self, client_socket, client_address): 
        cprint(f"TCP | Подключение с {client_address}", "green")
        try:
                while True:
                    try:
                        request = client_socket.recv(4096)
                        if not request:
                            break
                        
                        request = request.decode('utf-8')
                        print(f'TCP | Получен текст: {request}')
                        client_socket.send(b'TCP Paket')
                        
                    except ConnectionResetError:
                        cprint(f"TCP | Клиент {client_address} разорвал соединение", "red")
                        break
                    except UnicodeDecodeError as e:
                        cprint(f"TCP | Ошибка декодирования: {e}", "red")
                        break
        except Exception as e:
            cprint(f"TCP | Неожиданная ошибка: {e}", "red")
        finally:
            cprint(f"TCP | Соединение с {client_address} закрыто\n", "green")


    def handle_client_json(self, client_socket, client_address): 
        cprint(f"TCP | Подключение с {client_address}", "green")
        try:
            while True:
                data = client_socket.recv(4096)
                if not data:
                    break 
                
                json_data = json.loads(data.decode('utf-8'))
                cprint(f"TCP | Получен JSON: {json_data}", "blue")

                with open('server_client.json', 'w', encoding='utf-8') as file:
                    json.dump(json_data, file, ensure_ascii=False, indent=4)
                
                response = f"TCP ответ: JSON данные получены"
                # except json.JSONDecodeError:
                #     text_data = data.decode('utf-8')
                #     cprint(f"TCP | Получен текст: {text_data}", "yellow")
                    
                #     with open('server_client.json', 'w', encoding='utf-8') as file:
                #         json.dump(text_data, file, ensure_ascii=False, indent=4)
                    
                #     response = f"TCP ответ: {text_data}"
                
                client_socket.send(response.encode('utf-8'))
        except Exception as e:
            cprint(f"TCP | Ошибка при обработке клиента: {e}", "red")
        finally:
            client_socket.close()
            cprint(f"TCP | Соединение с {client_address} закрыто\n", "green")

    def ram_server(self):
        python_process = psutil.Process()
        print(f"RAM, используемая Python-процессом: {python_process.memory_info()[0] / 2.**30:.2f} GB")

    def list_users_client(self):
        try:
            with open('server_client.json', 'r', encoding='utf-8') as file:
                data = json.load(file)
                print("Данные клиента:", data)
        except Exception as e:
            print(f"Ошибка чтения файла: {e}")

if __name__ == "__main__":
    server = Server_na_soskax()
    server.start_server()
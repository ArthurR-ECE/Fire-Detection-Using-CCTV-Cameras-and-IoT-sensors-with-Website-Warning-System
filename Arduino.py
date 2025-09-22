import socket

esp32_ip = '192.168.100.43'
esp32_port = 12345

while True:
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        client_socket.connect((esp32_ip, esp32_port))
        print(f'Connected to {esp32_ip}:{esp32_port}')
        while True:
            # Receive data from the ESP32
            data_received = client_socket.recv(1024).decode()
            if not data_received:  # Check if no data is received
                print("No more data from ESP32. Closing the connection.")
                client_socket.close()
                break  # Exit the inner loop
            print(f'Received: {data_received}')
    except ConnectionRefusedError:
        print("Connection to the ESP32 server failed. Make sure the ESP32 server is running.")
    except Exception as e:
        print(f"An error occurred: {str(e)}")

import socket
import json
import time
import re

class YealinkSocketClient:
    def __init__(self, host, port=6024, password=None):
        """
        初始化客户端
        :param host: 设备IP
        :param port: 端口，默认6024 (根据文档)
        :param password: 鉴权密码 (根据文档，如有)
        """
        self.host = host
        self.port = port
        self.password = password
        self.sock = None

    def connect(self):
        """建立连接并处理鉴权"""
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(10)
            self.sock.connect((self.host, self.port))
            
            # 检查是否需要密码鉴权
            # 文档说明：收到 "Password:" 提示时需要输入
            initial_response = self._receive_partial()
            print(f"📡 连接响应: {initial_response}")

            if "Password:" in initial_response:
                if not self.password:
                    raise Exception("设备需要密码鉴权，但未提供密码")
                
                # 发送密码，格式为 "XXXX\r\n"
                pwd_msg = f"{self.password}\r\n"
                self.sock.sendall(pwd_msg.encode('utf-8'))
                print("🔑 正在鉴权...")

                auth_response = self._receive_partial()
                print(f"🛡️ 鉴权响应: {auth_response}")

                if "Invalid Password!" in auth_response:
                    raise Exception("密码错误")
                elif "welcome" not in auth_response.lower():
                    # 有些版本可能直接返回成功或无特定欢迎词，只要有非错误响应即视为通过
                    print("⚠️ 鉴权响应未包含欢迎信息，但尝试继续...")

            return True

        except Exception as e:
            print(f" 连接失败: {e}")
            self.disconnect()
            return False

    def disconnect(self):
        """断开连接"""
        if self.sock:
            self.sock.close()
            self.sock = None

    def _receive_partial(self):
        """接收部分数据（用于检测提示符）"""
        if not self.sock:
            return ""
        try:
            data = self.sock.recv(1024)
            return data.decode('utf-8').strip()
        except Exception:
            return ""

    def send_command(self, command, params=None):
        """
        发送指令
        文档格式: Command + 空格 + json字符串 + \r\n
        例如: system get version\r\n 或 system set status {"status":"wake-up"}\r\n
        """
        if not self.sock:
            print(" 未建立连接，请先调用 connect()")
            return None

        # 构建指令
        if params is None:
            # 无参数指令
            message = f"{command}\r\n"
        else:
            # 有参数指令: command + 空格 + json + \r\n
            json_str = json.dumps(params, ensure_ascii=False) # ensure_ascii=False 支持中文
            message = f"{command} {json_str}\r\n"
        
        try:
            print(f"📤 发送: {message.strip()}")
            self.sock.sendall(message.encode('utf-8'))
            
            # 接收响应
            # 文档说明：返回格式同样以 \r\n 结尾
            response = self.sock.recv(4096).decode('utf-8').strip()
            print(f"📥 响应: {response}")
            
            return response
            
        except Exception as e:
            print(f" 发送失败: {e}")
            return None

def main():
    # 配置信息 (请修改为你的设备信息)
    DEVICE_IP = "192.168.1.64"  # 替换为亿联屏的实际IP
    PASSWORD = "00"            # 如果设备开启了密码鉴权，请填写；否则保持None或空字符串
    
    # 创建客户端 (端口强制设为6024，符合文档)
    client = YealinkSocketClient(DEVICE_IP, port=6024, password=PASSWORD)

    if client.connect():
        print("\n✅ 连接成功，开始测试文档中的指令...\n")
        
        # --- 文档 3.2 章节：API指令测试 ---
        
        # 1. 获取系统版本信息 (无参数)
        # 格式: system get version
        #client.send_command("system get version")
        #time.sleep(1)

        # 2. 获取系统状态 (无参数)
        # 格式: system get status
        client.send_command("system get status")
        time.sleep(1)

        # 3. 设置系统状态 (带参数)
        # 格式: system set status {"status":"wake-up"}
        # 注意：文档提到部分设备如RoomConnect仅支持重启。这里演示唤醒。
        # 如果报错，可以尝试 "reboot"
        #wake_cmd = "system set status"
        #wake_params = {"status": "wake-up"}
        #client.send_command(wake_cmd, wake_params)
        #time.sleep(2) # 等待设备唤醒

        # 4. 获取设备列表 (无参数)
        # 格式: system get devices
        #client.send_command("system get devices")
        #time.sleep(1)

        # 5. 获取工作时间 (无参数)
        # 格式: system get uptime
        #client.send_command("system get uptime")
        #time.sleep(1)

        # 6. 获取CPU信息 (无参数)
        # 格式: system get cpu-info
        #client.send_command("system get cpu-info")
        #time.sleep(1)

        # 7. 获取内存信息 (SmartVision 40等设备)
        # 格式: system get memory-info
        #client.send_command("system get memory-info")
        #time.sleep(1)

        # 8. 获取硬件详细信息 (SmartVision 40等设备)
        # 格式: system get sys-info
        #client.send_command("system get sys-info")

        print("\n🔚 测试结束。")
        client.disconnect()
    else:
        print("❌ 无法连接到设备，请检查IP、端口(6024)、网络连接或密码设置。")

if __name__ == "__main__":
    main()
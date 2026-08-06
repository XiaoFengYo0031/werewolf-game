#!/usr/bin/env python3
"""
AI 狼人杀 - DeepSeek API 本地代理

功能：解决前端 HTML 调用 DeepSeek API 的 CORS 跨域问题
用法：
  1. 设置环境变量：set DEEPSEEK_API_KEY=sk-xxxxx（Windows）或 export DEEPSEEK_API_KEY=sk-xxxxx（Mac/Linux）
  2. 运行：python proxy.py
  3. 在 werewolf.html 设置面板中填入代理地址：http://localhost:8765/proxy

默认端口：8765
目标 API：tokendance.space
"""

import os
import sys
import json
import http.server
import urllib.request
import urllib.error
import ssl

# 配置
DEFAULT_PORT = 8765
API_KEY = os.environ.get('DEEPSEEK_API_KEY', '')
DEEPSEEK_API_URL = 'https://tokendance.space/gateway/v1/chat/completions'

class CORSProxyHandler(http.server.BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # 简化日志输出
        print(f"[{self.log_date_time_string()}] {self.address_string()} - {format % args}")

    def _set_cors_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type, Authorization')
        self.send_header('Access-Control-Max-Age', '86400')

    def do_OPTIONS(self):
        self.send_response(200)
        self._set_cors_headers()
        self.end_headers()

    def do_POST(self):
        if self.path != '/proxy':
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error":"Not Found"}')
            return

        # 读取请求体
        content_length = int(self.headers.get('Content-Length', 0))
        if content_length == 0:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b'{"error":"Empty body"}')
            return

        body = self.rfile.read(content_length)

        try:
            request_data = json.loads(body)
        except json.JSONDecodeError:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(b'{"error":"Invalid JSON"}')
            return

        # 构建转发请求
        api_key = request_data.get('api_key', API_KEY)
        if not api_key:
            self.send_response(401)
            self.end_headers()
            self.wfile.write(b'{"error":"Missing API Key"}')
            return

        # 移除 api_key 字段，只保留模型需要的参数
        forward_data = {k: v for k, v in request_data.items() if k != 'api_key'}

        # 默认补全 model
        if 'model' not in forward_data:
            forward_data['model'] = 'deepseek-chat'

        # 转发到 DeepSeek API
        req = urllib.request.Request(
            DEEPSEEK_API_URL,
            data=json.dumps(forward_data).encode('utf-8'),
            headers={
                'Content-Type': 'application/json',
                'Authorization': f'Bearer {api_key}'
            },
            method='POST'
        )

        try:
            # 忽略 SSL 证书验证（开发环境）
            context = ssl.create_default_context()
            context.check_hostname = False
            context.verify_mode = ssl.CERT_NONE

            with urllib.request.urlopen(req, context=context, timeout=60) as response:
                response_body = response.read()

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self._set_cors_headers()
            self.end_headers()
            self.wfile.write(response_body)

        except urllib.error.HTTPError as e:
            error_body = e.read()
            self.send_response(e.code)
            self.send_header('Content-Type', 'application/json')
            self._set_cors_headers()
            self.end_headers()
            self.wfile.write(error_body)

        except Exception as e:
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self._set_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({
                'error': str(e),
                'error_type': type(e).__name__
            }).encode('utf-8'))

    def do_GET(self):
        if self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self._set_cors_headers()
            self.end_headers()
            self.wfile.write(json.dumps({
                'status': 'ok',
                'api_key_configured': bool(API_KEY)
            }).encode('utf-8'))
            return

        self.send_response(404)
        self.end_headers()
        self.wfile.write(b'{"error":"Not Found. Use POST /proxy"}')


def run_server(port=DEFAULT_PORT):
    server_address = ('', port)
    httpd = http.server.HTTPServer(server_address, CORSProxyHandler)
    print(f"=" * 50)
    print(f"AI 狼人杀 - DeepSeek API 代理服务已启动")
    print(f"=" * 50)
    print(f"代理地址: http://localhost:{port}/proxy")
    print(f"健康检查: http://localhost:{port}/health")
    print(f"API Key: {'已配置（环境变量）' if API_KEY else '未配置（需前端传入）'}")
    print(f"=" * 50)
    print(f"按 Ctrl+C 停止服务")
    print(f"=" * 50)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\n服务已停止")


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description='AI 狼人杀 DeepSeek API 代理')
    parser.add_argument('--port', type=int, default=DEFAULT_PORT, help=f'代理端口（默认 {DEFAULT_PORT}）')
    args = parser.parse_args()
    run_server(args.port)

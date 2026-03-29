# -*- coding: utf-8 -*-
"""
WallGen Pro - AI壁纸生成器后端
Flask + Pollinations.ai (免费AI图像生成)
"""
from flask import Flask, render_template, request, jsonify, send_file, session
import os
import time
import uuid
import requests
from io import BytesIO
import base64

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'wallgen-pro-secret-2024')

# ====================== 配置 ======================
# Pollinations.ai - 免费AI图像生成，无需API Key
POLLinations_URL = "https://image.pollinations.ai/prompt/{prompt}?width=1080&height=1920&nologo=true&seed={seed}"

# 免费用户每天次数限制
FREE_DAILY_LIMIT = 3

# ====================== 路由 ======================
@app.route('/')
def index():
    """主页"""
    # 初始化每日次数
    today = time.strftime('%Y-%m-%d')
    if session.get('last_date') != today:
        session['last_date'] = today
        session['daily_used'] = 0
        session['is_member'] = False
    return render_template('index.html',
                           daily_used=session.get('daily_used', 0),
                           daily_limit=FREE_DAILY_LIMIT,
                           is_member=session.get('is_member', False))

@app.route('/generate', methods=['POST'])
def generate():
    """生成壁纸"""
    data = request.get_json()
    prompt = data.get('prompt', '').strip()

    if not prompt:
        return jsonify({'success': False, 'error': '请输入描述文字'})

    today = time.strftime('%Y-%m-%d')
    if session.get('last_date') != today:
        session['last_date'] = today
        session['daily_used'] = 0
        session['is_member'] = False

    # 检查次数
    if not session.get('is_member', False):
        if session.get('daily_used', 0) >= FREE_DAILY_LIMIT:
            return jsonify({
                'success': False,
                'error': f'今日免费次数已用完（{FREE_DAILY_LIMIT}/{FREE_DAILY_LIMIT}）',
                'code': 'LIMIT_EXCEEDED'
            })

    # 生成唯一种子
    seed = int(time.time() * 1000) % 1000000

    # 构建请求URL
    encoded_prompt = prompt.replace(' ', '%20').replace('\n', '%0A')
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1080&height=1920&nologo=true&seed={seed}"

    # 下载图片
    try:
        response = requests.get(url, timeout=60, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        if response.status_code != 200:
            return jsonify({'success': False, 'error': '生成失败，请重试'})
        img_data = response.content
    except Exception as e:
        return jsonify({'success': False, 'error': f'网络错误: {str(e)}'})

    # 更新计数
    session['daily_used'] = session.get('daily_used', 0) + 1

    # 转为base64返回
    img_base64 = base64.b64encode(img_data).decode('utf-8')

    return jsonify({
        'success': True,
        'image': f'data:image/png;base64,{img_base64}',
        'prompt': prompt,
        'daily_used': session['daily_used'],
        'daily_limit': FREE_DAILY_LIMIT if not session.get('is_member') else 'unlimited',
        'is_member': session.get('is_member', False)
    })

@app.route('/generate_landscape', methods=['POST'])
def generate_landscape():
    """生成横版壁纸"""
    data = request.get_json()
    prompt = data.get('prompt', '').strip()

    if not prompt:
        return jsonify({'success': False, 'error': '请输入描述文字'})

    today = time.strftime('%Y-%m-%d')
    if session.get('last_date') != today:
        session['last_date'] = today
        session['daily_used'] = 0
        session['is_member'] = False

    if not session.get('is_member', False):
        if session.get('daily_used', 0) >= FREE_DAILY_LIMIT:
            return jsonify({
                'success': False,
                'error': f'今日免费次数已用完（{FREE_DAILY_LIMIT}/{FREE_DAILY_LIMIT}）',
                'code': 'LIMIT_EXCEEDED'
            })

    seed = int(time.time() * 1000) % 1000000
    encoded_prompt = prompt.replace(' ', '%20').replace('\n', '%0A')
    url = f"https://image.pollinations.ai/prompt/{encoded_prompt}?width=1920&height=1080&nologo=true&seed={seed}"

    try:
        response = requests.get(url, timeout=60, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        if response.status_code != 200:
            return jsonify({'success': False, 'error': '生成失败，请重试'})
        img_data = response.content
    except Exception as e:
        return jsonify({'success': False, 'error': f'网络错误: {str(e)}'})

    session['daily_used'] = session.get('daily_used', 0) + 1
    img_base64 = base64.b64encode(img_data).decode('utf-8')

    return jsonify({
        'success': True,
        'image': f'data:image/png;base64,{img_base64}',
        'prompt': prompt,
        'daily_used': session['daily_used'],
        'daily_limit': FREE_DAILY_LIMIT if not session.get('is_member') else 'unlimited',
        'is_member': session.get('is_member', False)
    })

@app.route('/activate_member', methods=['POST'])
def activate_member():
    """激活会员（演示模式）"""
    data = request.get_json()
    code = data.get('code', '').strip()
    # 这里可以接入真实的会员验证逻辑
    # 目前使用简单演示码
    VALID_CODES = {
        'WALLGEN2024': True,
        'LAOJIN': True,
    }
    if code in VALID_CODES:
        session['is_member'] = True
        session['daily_used'] = 0
        return jsonify({'success': True, 'message': '会员已激活！'})
    return jsonify({'success': False, 'error': '无效的激活码'})

@app.route('/examples')
def examples():
    """示例提示词"""
    return jsonify({
        'examples': [
            "Cyberpunk neon city at night, rain on streets, glowing signs",
            "Japanese anime girl sitting by window, cherry blossoms, sunset",
            "Space galaxy with stars and nebula, purple and blue colors",
            "Mountain landscape at sunrise, mist, golden light, peaceful",
            "Glowing crystals cave, magical atmosphere, blue lighting",
            "Autumn forest path, fallen leaves, warm sunlight, cozy",
            "Ocean waves at sunset, dolphins jumping, orange sky",
            "Neon Tokyo street at night, rain reflections, cyberpunk",
            "Northern lights aurora borealis, snowy mountains, starlight",
            "Fantasy castle on floating island, clouds, dreamy sky",
        ]
    })

if __name__ == '__main__':
    # 本地调试模式
    # 生产环境使用 gunicorn: gunicorn -w 4 -b 0.0.0.0:5000 app:app
    app.run(debug=True, host='0.0.0.0', port=5000)

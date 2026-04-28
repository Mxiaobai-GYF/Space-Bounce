# -*- coding: utf-8 -*-
"""
跳一跳网页游戏
运行方式: python 跳一跳游戏.py
然后打开浏览器访问: http://127.0.0.1:8000
"""

import http.server
import socketserver
import webbrowser
import os

# 获取当前目录
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))

# 生成完整的HTML游戏代码
HTML_CONTENT = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
    <title>跳一跳</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; -webkit-tap-highlight-color: transparent; user-select: none; }
        
        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            display: flex;
            align-items: center;
            justify-content: center;
            overflow: hidden;
            touch-action: none;
        }
        
        #gameContainer {
            position: relative;
            width: 100%;
            max-width: 400px;
            height: 100vh;
            max-height: 700px;
            background: linear-gradient(180deg, #1a1a2e 0%, #16213e 50%, #0f3460 100%);
            border-radius: 20px;
            overflow: hidden;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        
        #gameCanvas { width: 100%; height: 100%; display: block; }
        
        #ui {
            position: absolute;
            top: 20px;
            left: 0;
            right: 0;
            display: flex;
            justify-content: space-between;
            padding: 0 20px;
            pointer-events: none;
        }
        
        .score-box {
            background: rgba(255,255,255,0.15);
            backdrop-filter: blur(10px);
            padding: 10px 20px;
            border-radius: 25px;
            color: white;
            font-size: 18px;
            font-weight: bold;
            border: 1px solid rgba(255,255,255,0.2);
        }
        
        #startScreen, #gameOverScreen {
            position: absolute;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(0,0,0,0.7);
            backdrop-filter: blur(5px);
            display: flex;
            flex-direction: column;
            align-items: center;
            justify-content: center;
            color: white;
            z-index: 10;
        }
        
        .title {
            font-size: 42px;
            font-weight: bold;
            margin-bottom: 10px;
            background: linear-gradient(120deg, #fff 0%, #667eea 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
        }
        
        .subtitle {
            font-size: 14px;
            opacity: 0.8;
            margin-bottom: 40px;
        }
        
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 15px 50px;
            font-size: 18px;
            border-radius: 30px;
            cursor: pointer;
            margin: 10px;
            box-shadow: 0 5px 20px rgba(102,126,234,0.4);
        }
        
        .btn:active { transform: scale(0.95); }
        
        #gameOverScreen { display: none; }
        
        .final-score {
            font-size: 64px;
            font-weight: bold;
            background: linear-gradient(120deg, #fff 0%, #f093fb 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 20px 0;
        }
        
        .best-score {
            font-size: 16px;
            opacity: 0.7;
            margin-bottom: 30px;
        }

        /* 力度指示条（石油条风格） */
        #powerBar {
            position: absolute;
            bottom: 40px;
            left: 50%;
            transform: translateX(-50%);
            width: 220px;
            height: 18px;
            background: rgba(0,0,0,0.5);
            border-radius: 10px;
            border: 2px solid rgba(255,255,255,0.2);
            overflow: hidden;
            opacity: 0;
            transition: opacity 0.2s;
        }
        
        #powerFill {
            height: 100%;
            width: 0%;
            background: linear-gradient(90deg, #4ade80 0%, #facc15 50%, #ef4444 100%);
            border-radius: 8px;
            transition: width 0.05s linear;
            position: relative;
        }
        
        /* 力度条内的高光效果 */
        #powerFill::after {
            content: '';
            position: absolute;
            top: 2px;
            left: 4px;
            right: 4px;
            height: 4px;
            background: rgba(255,255,255,0.4);
            border-radius: 4px;
        }
        
        /* 力度刻度线 */
        #powerBar::before {
            content: '';
            position: absolute;
            top: 0; bottom: 0;
            left: 50%;
            width: 2px;
            background: rgba(255,255,255,0.3);
            z-index: 1;
        }


        
        .hint {
            position: absolute;
            bottom: 70px;
            left: 50%;
            transform: translateX(-50%);
            color: rgba(255,255,255,0.6);
            font-size: 14px;
            pointer-events: none;
            white-space: nowrap;
        }

        /* 力度数字显示 */
        #powerNum {
            position: absolute;
            bottom: 112px;
            left: 50%;
            transform: translateX(-50%);
            color: rgba(255,255,255,0.8);
            font-size: 14px;
            font-weight: bold;
            opacity: 0;
            pointer-events: none;
        }
        
        @keyframes float {
            0%, 100% { transform: translateY(0); }
            50% { transform: translateY(-10px); }
        }
        .floating { animation: float 2s ease-in-out infinite; }
    </style>
</head>
<body>
    <div id="gameContainer">
        <canvas id="gameCanvas"></canvas>
        
        <div id="ui">
            <div class="score-box" id="currentScore">得分: 0</div>
            <div class="score-box" id="bestScore">最高: 0</div>
        </div>

        <div id="powerNum">力度: 0</div>
        <div id="powerBar">
            <div id="powerFill"></div>
        </div>
        
        <div class="hint" id="hint">滑动蓄力，松开跳跃</div>
        
        <div id="startScreen">
            <div class="title floating">跳一跳</div>
            <div class="subtitle">点击开始 · 长按蓄力 · 跳跃得分</div>
            <button class="btn" id="startBtn">开始游戏</button>
        </div>
        
        <div id="gameOverScreen">
            <div class="title">游戏结束</div>
            <div class="final-score" id="finalScore">0</div>
            <div class="best-score" id="bestScoreText">最高得分: 0</div>
            <button class="btn" id="restartBtn">再来一次</button>
            <button class="btn" id="menuBtn" style="background: rgba(255,255,255,0.2);">返回主页</button>
        </div>
    </div>

    <script>
        const CONFIG = {
            gravity: 0.55,        // 重力加速度
            jumpPower: 13,        // 基础跳跃力
            maxPower: 20,        // 最大跳跃力（含蓄力加成）
            minJump: 6,          // 最小有效跳跃力
            platformWidth: 80,    // 平台宽度
            platformHeight: 15,   // 平台高度
            playerSize: 24,       // 玩家大小
            powerRate: 0.25,     // 蓄力速度（每帧增加量）
            cameraOffset: 0.62,   // 相机偏移比例
            colors: {
                platforms: ['#667eea', '#f093fb', '#4facfe', '#43e97b', '#fa709a', '#fee140', '#a8edea', '#ff9a9e', '#a18cd1', '#fbc2eb'],
                player: '#ffffff',
                star: '#ffd700'
            }
        };

        let canvas, ctx;
        let gameState = 'menu';
        let score = 0;
        let bestScore = parseInt(localStorage.getItem('jumpBest_v2')) || 0;
        
        // 玩家状态
        let player = {
            x: 0, y: 0,
            vx: 0, vy: 0,
            rotation: 0,
            grounded: false,       // 是否在平台上
            lastPlatform: null     // 上次落地的平台
        };
        
        let platforms = [];
        let stars = [];
        let particles = [];
        let cameraY = 0;
        
        let isCharging = false;
        let power = 0;
        let dragDir = 0;          // 拖拽方向：-1=左, 0=无, 1=右
        let dragOffset = 0;        // 拖拽偏移量（0-100）
        let startX = 0;            // 起始触摸X坐标
        let lastTime = 0;
        let lastPlayerY = 0;

        function init() {
            canvas = document.getElementById('gameCanvas');
            ctx = canvas.getContext('2d');
            resizeCanvas();
            window.addEventListener('resize', resizeCanvas);
            
            // 触摸和鼠标事件
            canvas.addEventListener('touchstart', handleStart, { passive: false });
            canvas.addEventListener('touchend', handleEnd, { passive: false });
            canvas.addEventListener('touchcancel', handleEnd, { passive: false });
            canvas.addEventListener('touchmove', handleMove, { passive: false });
            canvas.addEventListener('mousedown', handleStart);
            canvas.addEventListener('mouseup', handleEnd);
            canvas.addEventListener('mouseleave', handleEnd);
            canvas.addEventListener('mousemove', handleMove);
            
            document.getElementById('startBtn').onclick = startGame;
            document.getElementById('restartBtn').onclick = startGame;
            document.getElementById('menuBtn').onclick = showMenu;
            
            document.getElementById('bestScore').textContent = '最高: ' + bestScore;
            requestAnimationFrame(gameLoop);
        }

        function resizeCanvas() {
            const c = document.getElementById('gameContainer');
            canvas.width = c.clientWidth;
            canvas.height = c.clientHeight;
        }

        function startGame() {
            gameState = 'playing';
            score = 0;
            platforms = [];
            stars = [];
            particles = [];
            
            document.getElementById('startScreen').style.display = 'none';
            document.getElementById('gameOverScreen').style.display = 'none';
            document.getElementById('currentScore').textContent = '得分: 0';
            document.getElementById('hint').style.opacity = '1';
            document.getElementById('powerBar').style.opacity = '0';
            document.getElementById('powerNum').style.opacity = '0';
            
            // 起始平台（宽一些，便于开始）
            const startPlatform = {
                x: canvas.width / 2 - 60,
                y: canvas.height - 100,
                width: 120,
                height: CONFIG.platformHeight,
                color: CONFIG.colors.platforms[0],
                scored: false
            };
            platforms.push(startPlatform);
            
            player.x = startPlatform.x + startPlatform.width / 2 - CONFIG.playerSize / 2;
            player.y = startPlatform.y - CONFIG.playerSize;
            player.vx = 0;
            player.vy = 0;
            player.rotation = 0;
            player.grounded = true;
            player.lastPlatform = startPlatform;
            lastPlayerY = player.y;
            
            generateInitialPlatforms();
            cameraY = 0;
        }

        function generateInitialPlatforms() {
            let lastY = platforms[platforms.length - 1].y;
            for (let i = 0; i < 12; i++) {
                lastY = generatePlatform(lastY);
            }
        }

        function generatePlatform(lastY) {
            const gap = 65 + Math.random() * 55;  // 平台间距
            const y = lastY - gap;
            const w = CONFIG.platformWidth - Math.random() * 15;
            const x = Math.random() * (canvas.width - w);
            const color = CONFIG.colors.platforms[Math.floor(Math.random() * CONFIG.colors.platforms.length)];
            
            platforms.push({
                x, y,
                width: w,
                height: CONFIG.platformHeight,
                color,
                scored: false
            });
            
            // 随机生成星星（在平台中间上方）
            if (Math.random() < 0.28) {
                stars.push({
                    x: x + w / 2,
                    y: y - 35 - Math.random() * 25,
                    size: 12,
                    rotation: 0,
                    collected: false
                });
            }
            
            return y;
        }

        function handleStart(e) {
            e.preventDefault();
            if (gameState !== 'playing') return;
            if (!player.grounded) return;  // 空中不能蓄力
            isCharging = true;
            power = 0;
            dragDir = 0;
            dragOffset = 0;
            startX = e.touches ? e.touches[0].clientX : e.clientX;
            document.getElementById('powerBar').style.opacity = '1';
            document.getElementById('powerNum').style.opacity = '1';
            document.getElementById('hint').style.opacity = '0';
        }
        
        function handleMove(e) {
            e.preventDefault();
            if (!isCharging || gameState !== 'playing') return;
            
            const currentX = e.touches ? e.touches[0].clientX : e.clientX;
            const deltaX = currentX - startX;
            const maxDrag = 80;  // 最大拖拽距离
            
            // 计算拖拽方向和强度
            dragOffset = Math.min(Math.abs(deltaX) / maxDrag, 1) * 100;
            
            if (deltaX < -10) {
                // 向左拖拽 → 跳跃方向向右
                dragDir = 1;
            } else if (deltaX > 10) {
                // 向右拖拽 → 跳跃方向向左
                dragDir = -1;
            } else {
                dragDir = 0;
            }
        }
        
        // 蓄力时不更新方向指示器，只在render时绘制

        function handleEnd(e) {
            e.preventDefault();
            if (!isCharging || gameState !== 'playing') return;
            isCharging = false;
            document.getElementById('powerBar').style.opacity = '0';
            document.getElementById('powerNum').style.opacity = '0';
            
            if (power < CONFIG.minJump) return;  // 力度太小不跳
            
            const jumpForce = Math.min(CONFIG.jumpPower + power * 0.15, CONFIG.maxPower);
            
            // 跳跃方向：根据拖拽方向（反向）和强度
            // dragDir: -1=右滑=跳跃向左, 1=左滑=跳跃向右
            const dirStrength = dragDir * (dragOffset / 100) * 5;
            
            player.vy = -jumpForce;
            player.vx = dirStrength;
            player.grounded = false;
            player.lastPlatform = null;
            
            // 重置方向
            dragDir = 0;
            dragOffset = 0;
            
            createJumpParticles();
        }

        function gameLoop(ts) {
            const dt = Math.min((ts - lastTime) / 16.67, 3);
            lastTime = ts;
            update(dt);
            render();
            requestAnimationFrame(gameLoop);
        }

        function update(dt) {
            if (gameState !== 'playing') return;
            
            // 蓄力更新
            if (isCharging) {
                power = Math.min(power + CONFIG.powerRate * dt, 100);
                const pct = power + '%';
                document.getElementById('powerFill').style.width = pct;
                document.getElementById('powerNum').textContent = '力度: ' + Math.round(power);
            }
            
            // 物理更新
            lastPlayerY = player.y;
            player.vy += CONFIG.gravity * dt;
            player.x += player.vx * dt;
            player.y += player.vy * dt;
            
            // 旋转（仅在空中）
            if (!player.grounded) {
                player.rotation += player.vx * 0.04 * dt;
            }
            
            // 水平边界
            if (player.x < 0) {
                player.x = 0;
                player.vx *= -0.3;
            }
            if (player.x > canvas.width - CONFIG.playerSize) {
                player.x = canvas.width - CONFIG.playerSize;
                player.vx *= -0.3;
            }
            
            // 碰撞检测（必须在位置更新之后）
            player.grounded = false;
            const playerBottom = player.y + CONFIG.playerSize;
            const playerCenterX = player.x + CONFIG.playerSize / 2;
            
            for (const p of platforms) {
                // 检查是否从上方落到平台上
                const wasAbove = lastPlayerY + CONFIG.playerSize <= p.y + 4;
                const nowInside = playerBottom >= p.y && playerBottom <= p.y + p.height + player.vy + 8;
                const horizontalOverlap = playerCenterX > p.x && playerCenterX < p.x + p.width;
                const fallingDown = player.vy >= 0;
                
                if (wasAbove && nowInside && horizontalOverlap && fallingDown) {
                    player.y = p.y - CONFIG.playerSize;
                    player.vy = 0;
                    player.vx *= 0.8;
                    player.grounded = true;
                    
                    // 计分：只有落在新平台上才计分
                    if (player.lastPlatform !== p) {
                        player.lastPlatform = p;
                        if (!p.scored) {
                            p.scored = true;
                            score++;
                            document.getElementById('currentScore').textContent = '得分: ' + score;
                            createScoreParticles(playerCenterX, player.y);
                        }
                    }
                    break;
                }
            }
            
            // 落地后停止旋转
            if (player.grounded && Math.abs(player.rotation) > 0.1) {
                player.rotation *= 0.85;
            } else if (player.grounded) {
                player.rotation = 0;
            }
            
            // 星星收集
            for (const s of stars) {
                if (!s.collected && checkStarCollision(player, s)) {
                    s.collected = true;
                    score += 5;
                    document.getElementById('currentScore').textContent = '得分: ' + score;
                    createStarParticles(s.x, s.y);
                }
            }
            
            // 相机跟随（向上）
            const targetY = player.y - canvas.height * CONFIG.cameraOffset;
            if (targetY < cameraY) {
                cameraY += (targetY - cameraY) * 0.08 * dt;
                
                // 动态生成新平台
                while (platforms[platforms.length - 1].y > cameraY - 300) {
                    generatePlatform(platforms[platforms.length - 1].y);
                }
                
                // 清理已离开视口的平台和星星
                platforms = platforms.filter(p => p.y < cameraY + canvas.height + 100);
                stars = stars.filter(s => s.y < cameraY + canvas.height + 100 && !s.collected);
            }
            
            // 粒子更新
            particles = particles.filter(p => {
                p.x += p.vx * dt;
                p.y += p.vy * dt;
                p.vy += 0.1 * dt;
                p.life -= 0.03 * dt;
                p.r += p.rs * dt;
                return p.life > 0;
            });
            
            for (const s of stars) {
                s.rotation += 0.03 * dt;
            }
            
            // 游戏结束检测
            if (player.y > cameraY + canvas.height + 80) {
                gameOver();
            }
        }

        function checkStarCollision(player, s) {
            const px = player.x + CONFIG.playerSize / 2;
            const py = player.y + CONFIG.playerSize / 2;
            const dx = px - s.x;
            const dy = py - s.y;
            return Math.sqrt(dx * dx + dy * dy) < s.size + CONFIG.playerSize / 2;
        }

        function render() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            drawBgStars();
            
            // 绘制平台
            for (const p of platforms) {
                drawPlatform(p);
            }
            
            // 绘制星星
            for (const s of stars) {
                if (!s.collected) drawStar(s);
            }
            
            // 绘制粒子
            for (const p of particles) {
                ctx.save();
                ctx.translate(p.x, p.y - cameraY);
                ctx.rotate(p.r);
                ctx.globalAlpha = p.life;
                ctx.fillStyle = p.c;
                ctx.beginPath();
                ctx.arc(0, 0, p.s, 0, Math.PI * 2);
                ctx.fill();
                ctx.restore();
            }
            
            // 绘制玩家
            drawPlayer();
            
            // 蓄力时绘制方向指示箭头（从玩家头顶延伸）
            if (isCharging && dragDir !== 0) {
                drawDirIndicator();
            }
        }

        function drawBgStars() {
            ctx.fillStyle = 'rgba(255,255,255,0.35)';
            const seed = 7919;
            for (let i = 0; i < 60; i++) {
                const x = (i * seed * 13) % canvas.width;
                const baseY = (i * seed * 17) % (canvas.height * 5);
                const y = (baseY + Date.now() * 0.005 * (i % 3 + 1)) % (canvas.height * 2) - cameraY * 0.08;
                ctx.beginPath();
                ctx.arc(x, y, 1 + (i % 2), 0, Math.PI * 2);
                ctx.fill();
            }
        }

        function drawPlatform(p) {
            const y = p.y - cameraY;
            
            ctx.save();
            ctx.shadowColor = 'rgba(0,0,0,0.25)';
            ctx.shadowBlur = 6;
            ctx.shadowOffsetY = 3;
            
            const grad = ctx.createLinearGradient(p.x, y, p.x, y + p.height);
            grad.addColorStop(0, p.color);
            grad.addColorStop(1, shadeColor(p.color, -30));
            
            ctx.fillStyle = grad;
            ctx.beginPath();
            ctx.roundRect(p.x, y, p.width, p.height, 6);
            ctx.fill();
            
            // 高光
            ctx.shadowColor = 'transparent';
            ctx.fillStyle = 'rgba(255,255,255,0.2)';
            ctx.beginPath();
            ctx.roundRect(p.x + 4, y + 2, p.width - 8, 3, 2);
            ctx.fill();
            ctx.restore();
        }

        function drawStar(s) {
            const y = s.y - cameraY;
            ctx.save();
            ctx.translate(s.x, y);
            ctx.rotate(s.rotation);
            ctx.shadowColor = '#ffd700';
            ctx.shadowBlur = 15;
            ctx.fillStyle = '#ffd700';
            ctx.beginPath();
            for (let i = 0; i < 5; i++) {
                const a = (i * 4 * Math.PI) / 5 - Math.PI / 2;
                ctx.lineTo(Math.cos(a) * s.size, Math.sin(a) * s.size);
                const ia = a + Math.PI / 5;
                ctx.lineTo(Math.cos(ia) * s.size * 0.4, Math.sin(ia) * s.size * 0.4);
            }
            ctx.closePath();
            ctx.fill();
            ctx.restore();
        }

        function drawPlayer() {
            const y = player.y - cameraY;
            ctx.save();
            ctx.translate(player.x + CONFIG.playerSize / 2, y + CONFIG.playerSize / 2);
            ctx.rotate(player.rotation);
            
            // 阴影
            ctx.fillStyle = 'rgba(0,0,0,0.2)';
            ctx.beginPath();
            ctx.ellipse(2, 3, CONFIG.playerSize / 2, CONFIG.playerSize / 2.6, 0, 0, Math.PI * 2);
            ctx.fill();
            
            // 身体
            const grad = ctx.createRadialGradient(0, -2, 0, 0, 0, CONFIG.playerSize / 2);
            grad.addColorStop(0, '#ffffff');
            grad.addColorStop(1, '#dddddd');
            ctx.fillStyle = grad;
            ctx.shadowColor = 'rgba(255,255,255,0.4)';
            ctx.shadowBlur = 10;
            ctx.beginPath();
            ctx.arc(0, 0, CONFIG.playerSize / 2, 0, Math.PI * 2);
            ctx.fill();
            
            // 眼睛
            ctx.shadowBlur = 0;
            ctx.fillStyle = '#333';
            ctx.beginPath();
            ctx.arc(-3.5, -2, 2.2, 0, Math.PI * 2);
            ctx.arc(3.5, -2, 2.2, 0, Math.PI * 2);
            ctx.fill();
            
            // 腮红
            ctx.fillStyle = 'rgba(255,140,140,0.35)';
            ctx.beginPath();
            ctx.ellipse(-7, 2, 3, 2, 0, 0, Math.PI * 2);
            ctx.ellipse(7, 2, 3, 2, 0, 0, Math.PI * 2);
            ctx.fill();
            
            ctx.restore();
        }

        function drawDirIndicator() {
            // 绘制抛物线轨迹预览
            const px = player.x + CONFIG.playerSize / 2;
            const py = player.y - cameraY + CONFIG.playerSize / 2;  // 玩家中心
            const headSize = 8;
            
            // 计算跳跃初速度（与 handleEnd 保持一致）
            const jumpForce = Math.min(CONFIG.jumpPower + power * 0.15, CONFIG.maxPower);
            const dirStrength = dragDir * (dragOffset / 100) * 5;
            const vx0 = dirStrength;
            const vy0 = -jumpForce;
            
            // 抛物线模拟
            const points = [];
            const dt = 2;  // 时间步长
            const maxSteps = 40;  // 最多模拟帧数
            
            let x = px, y = py;
            let vx = vx0, vy = vy0;
            
            for (let i = 0; i < maxSteps; i++) {
                points.push({ x, y });
                vx = vx * 0.99;  // 轻微空气阻力
                vy += CONFIG.gravity * dt;
                x += vx * dt;
                y += vy * dt;
                
                // 到达底部就停止
                if (y > canvas.height + 100) break;
            }
            
            ctx.save();
            
            // 根据方向选择颜色
            const color = dragDir === 1 ? '#4facfe' : '#f093fb';
            
            // 绘制轨迹点（虚线圆点效果）
            ctx.setLineDash([]);
            for (let i = 0; i < points.length; i++) {
                const p = points[i];
                const alpha = 1 - (i / points.length) * 0.6;  // 越远越淡
                const size = 4 - (i / points.length) * 1.5;   // 越远越小
                
                ctx.globalAlpha = alpha;
                ctx.fillStyle = color;
                ctx.shadowColor = color;
                ctx.shadowBlur = 6;
                ctx.beginPath();
                ctx.arc(p.x, p.y, Math.max(size, 1.5), 0, Math.PI * 2);
                ctx.fill();
            }
            
            // 绘制起始位置的向上箭头（表示起跳方向）
            ctx.globalAlpha = 0.9;
            ctx.shadowBlur = 10;
            
            // 小箭头指向起跳方向
            const arrowLen = 20;
            const ax = px, ay = py;
            const aex = ax, aey = ay - arrowLen;
            
            ctx.strokeStyle = color;
            ctx.lineWidth = 2.5;
            ctx.lineCap = 'round';
            ctx.beginPath();
            ctx.moveTo(ax, ay);
            ctx.lineTo(aex, aey);
            ctx.stroke();
            
            // 箭头三角
            ctx.fillStyle = color;
            ctx.beginPath();
            ctx.moveTo(aex, aey);
            ctx.lineTo(aex - headSize / 1.5, aey + headSize);
            ctx.lineTo(aex + headSize / 1.5, aey + headSize);
            ctx.closePath();
            ctx.fill();
            
            // 绘制终点标记（星星）
            if (points.length > 3) {
                const endP = points[points.length - 1];
                ctx.globalAlpha = 0.7;
                ctx.fillStyle = '#ffd700';
                ctx.shadowColor = '#ffd700';
                ctx.shadowBlur = 8;
                // 画个小星星表示落点
                const starSize = 6;
                ctx.beginPath();
                for (let i = 0; i < 5; i++) {
                    const a = (i * 4 * Math.PI) / 5 - Math.PI / 2;
                    ctx.lineTo(endP.x + Math.cos(a) * starSize, endP.y + Math.sin(a) * starSize);
                    const ia = a + Math.PI / 5;
                    ctx.lineTo(endP.x + Math.cos(ia) * starSize * 0.4, endP.y + Math.sin(ia) * starSize * 0.4);
                }
                ctx.closePath();
                ctx.fill();
            }
            
            ctx.restore();
        }

        function createJumpParticles() {
            for (let i = 0; i < 8; i++) {
                particles.push({
                    x: player.x + CONFIG.playerSize / 2,
                    y: player.y + CONFIG.playerSize,
                    vx: (Math.random() - 0.5) * 4,
                    vy: -Math.random() * 3 - 0.5,
                    s: 3 + Math.random() * 3,
                    c: '#fff',
                    life: 1,
                    r: 0,
                    rs: 0.12
                });
            }
        }

        function createScoreParticles(x, y) {
            for (let i = 0; i < 5; i++) {
                particles.push({
                    x, y,
                    vx: (Math.random() - 0.5) * 3,
                    vy: -Math.random() * 4 - 1,
                    s: 2 + Math.random() * 2,
                    c: '#ffd700',
                    life: 1,
                    r: 0,
                    rs: 0
                });
            }
        }

        function createStarParticles(x, y) {
            for (let i = 0; i < 14; i++) {
                const a = (i / 14) * Math.PI * 2;
                particles.push({
                    x, y,
                    vx: Math.cos(a) * 4,
                    vy: Math.sin(a) * 4,
                    s: 3,
                    c: '#ffd700',
                    life: 1,
                    r: 0,
                    rs: 0
                });
            }
        }

        function shadeColor(c, p) {
            const n = parseInt(c.replace('#', ''), 16);
            const a = Math.round(2.55 * p);
            const r = Math.max(0, Math.min(255, (n >> 16) + a));
            const g = Math.max(0, Math.min(255, ((n >> 8) & 0xff) + a));
            const b = Math.max(0, Math.min(255, (n & 0xff) + a));
            return '#' + (0x1000000 + r * 0x10000 + g * 0x100 + b).toString(16).slice(1);
        }

        function gameOver() {
            if (gameState === 'gameover') return;
            gameState = 'gameover';
            isCharging = false;
            document.getElementById('powerBar').style.opacity = '0';
            document.getElementById('powerNum').style.opacity = '0';
            
            if (score > bestScore) {
                bestScore = score;
                localStorage.setItem('jumpBest_v2', bestScore);
                document.getElementById('bestScore').textContent = '最高: ' + bestScore;
            }
            document.getElementById('finalScore').textContent = score;
            document.getElementById('bestScoreText').textContent = '最高得分: ' + bestScore;
            document.getElementById('gameOverScreen').style.display = 'flex';
        }

        function showMenu() {
            gameState = 'menu';
            isCharging = false;
            document.getElementById('gameOverScreen').style.display = 'none';
            document.getElementById('startScreen').style.display = 'flex';
            document.getElementById('powerBar').style.opacity = '0';
            document.getElementById('powerNum').style.opacity = '0';
        }

        window.onload = init;
    </script>
</body>
</html>'''

class GameHandler(http.server.SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '/index.html':
            self.send_response(200)
            self.send_header('Content-type', 'text/html; charset=utf-8')
            self.end_headers()
            self.wfile.write(HTML_CONTENT.encode('utf-8'))
        else:
            super().do_GET()
    
    def log_message(self, format, *args):
        pass  # 禁用日志输出

if __name__ == '__main__':
    PORT = 8000
    
    print('=' * 50)
    print('  跳一跳游戏')
    print('=' * 50)
    print()
    print('  请在浏览器打开: http://127.0.0.1:' + str(PORT))
    print()
    print('  游戏玩法:')
    print('    1. 按住屏幕并滑动蓄力（滑动方向决定跳跃反方向）')
    print('    2. 向左滑=向右跳，向右滑=向左跳')
    print('    3. 落在平台上得分（每个平台只能计分一次）')
    print('    4. 吃到星星额外+5分')
    print('    5. 掉落则游戏结束')
    print()
    print('=' * 50)
    
    # 自动打开浏览器
    import threading
    def open_browser():
        import time
        time.sleep(1.2)
        webbrowser.open('http://127.0.0.1:' + str(PORT))
    
    threading.Thread(target=open_browser, daemon=True).start()
    
    with socketserver.TCPServer(('127.0.0.1', PORT), GameHandler) as httpd:
        print('  服务器已启动，按 Ctrl+C 停止')
        print()
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print()
            print('  游戏已关闭')

import pygame
import math

def generate_tone(frequency, duration, volume=0.5, sample_rate=22050):
    """
    生成指定频率和持续时间的音调
    :param frequency: 音频频率
    :param duration: 持续时间（秒）
    :param volume: 音量 (0.0-1.0)
    :param sample_rate: 采样率
    :return: pygame Sound 对象
    """
    n_samples = int(round(duration * sample_rate))
    
    # 生成正弦波
    buf = bytearray()
    for i in range(n_samples):
        t = float(i) / sample_rate    # 时间
        wave = volume * 127 * math.sin(2 * math.pi * frequency * t)
        buf.append(int(127 + wave))
    
    # 将单声道转换为双声道
    stereo_buf = bytearray()
    for b in buf:
        stereo_buf.append(b)  # 左声道
        stereo_buf.append(b)  # 右声道
    
    sound = pygame.mixer.Sound(buffer=stereo_buf)
    return sound

# 创建音效字典
def load_sounds():
    """加载游戏中所需的各种音效"""
    pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)
    
    sounds = {}
    sounds['paddle_hit'] = generate_tone(440, 0.1, 0.3)    # 挡板撞击声
    sounds['brick_hit'] = generate_tone(660, 0.15, 0.4)   # 砖块撞击声
    sounds['wall_hit'] = generate_tone(220, 0.1, 0.2)     # 墙壁撞击声
    sounds['score_up'] = generate_tone(880, 0.2, 0.5)     # 得分音效
    
    return sounds
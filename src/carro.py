import pybullet as p
import pybullet_data
import time
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import requests  # Nova biblioteca para comunicação HTTP
import json
import math

# Configuração do Node-RED
NODE_RED_URL = "http://localhost:1880/dados-robo"  # Ajuste conforme seu endpoint no Node-RED

# =============================================================================
# 1. URDF DO ROBÔ 4WD (VISUAL MAX VERSTAPPEN - FÍSICA INTOCADA - COPIA FIEL)
# =============================================================================
def create_mobile_robot_4wd():
    # AQUI ESTÁ A MÁGICA: Adicionamos visuais extras (amarelo/vermelho) 
    # SEM adicionar colisão ou peso extra. A física é exatamente a mesma.
    urdf = """<?xml version="1.0"?>
<robot name="mobile_robot_4wd">
  <material name="rb_navy"><color rgba="0.04 0.08 0.25 1"/></material>
  <material name="rb_yellow"><color rgba="1.0 0.8 0.0 1"/></material>
  <material name="rb_red"><color rgba="0.9 0.0 0.0 1"/></material>
  <material name="black"><color rgba="0.1 0.1 0.1 1"/></material>
 
  <link name="base_link">
    <visual>
      <geometry><box size="0.5 0.3 0.1"/></geometry>
      <material name="rb_navy"/>
    </visual>

    <visual>
      <origin xyz="0.15 0 0.055" rpy="0 0 0"/> <geometry><box size="0.2 0.15 0.01"/></geometry>
      <material name="rb_yellow"/>
    </visual>

    <visual>
      <origin xyz="-0.1 0.14 0.055" rpy="0 0 0"/>
      <geometry><box size="0.3 0.02 0.01"/></geometry>
      <material name="rb_red"/>
    </visual>

    <visual>
      <origin xyz="-0.1 -0.14 0.055" rpy="0 0 0"/>
      <geometry><box size="0.3 0.02 0.01"/></geometry>
      <material name="rb_red"/>
    </visual>

    <collision><geometry><box size="0.5 0.3 0.1"/></geometry></collision>
    <inertial><mass value="10.0"/><inertia ixx="0.1" ixy="0" ixz="0" iyy="0.1" iyz="0" izz="0.1"/></inertial>
  </link>

  <link name="fl_wheel"><visual><geometry><cylinder length="0.05" radius="0.1"/></geometry><material name="black"/></visual><collision><geometry><cylinder length="0.05" radius="0.1"/></geometry></collision><inertial><mass value="1.0"/><inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/></inertial></link>
  <joint name="fl_joint" type="continuous"><parent link="base_link"/><child link="fl_wheel"/><origin rpy="-1.57 0 0" xyz="0.15 0.175 -0.05"/><axis xyz="0 0 1"/></joint>

  <link name="fr_wheel"><visual><geometry><cylinder length="0.05" radius="0.1"/></geometry><material name="black"/></visual><collision><geometry><cylinder length="0.05" radius="0.1"/></geometry></collision><inertial><mass value="1.0"/><inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/></inertial></link>
  <joint name="fr_joint" type="continuous"><parent link="base_link"/><child link="fr_wheel"/><origin rpy="-1.57 0 0" xyz="0.15 -0.175 -0.05"/><axis xyz="0 0 1"/></joint>

  <link name="rl_wheel"><visual><geometry><cylinder length="0.05" radius="0.1"/></geometry><material name="black"/></visual><collision><geometry><cylinder length="0.05" radius="0.1"/></geometry></collision><inertial><mass value="1.0"/><inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/></inertial></link>
  <joint name="rl_joint" type="continuous"><parent link="base_link"/><child link="rl_wheel"/><origin rpy="-1.57 0 0" xyz="-0.15 0.175 -0.05"/><axis xyz="0 0 1"/></joint>

  <link name="rr_wheel"><visual><geometry><cylinder length="0.05" radius="0.1"/></geometry><material name="black"/></visual><collision><geometry><cylinder length="0.05" radius="0.1"/></geometry></collision><inertial><mass value="1.0"/><inertia ixx="0.01" ixy="0" ixz="0" iyy="0.01" iyz="0" izz="0.01"/></inertial></link>
  <joint name="rr_joint" type="continuous"><parent link="base_link"/><child link="rr_wheel"/><origin rpy="-1.57 0 0" xyz="-0.15 -0.175 -0.05"/><axis xyz="0 0 1"/></joint>
</robot>
"""
    with open("mobile_robot_4wd.urdf", "w") as f: 
        f.write(urdf)

# =============================================================================
# FUNÇÃO AUXILIAR: COMUNICAÇÃO NODE-RED
# =============================================================================
def send_to_node_red(data_dict):
    """Envia dados e RECEBE comandos do Node-RED."""
    try:
        # Agora capturamos a resposta (response)
        response = requests.post(NODE_RED_URL, json=data_dict, timeout=0.05)
        if response.status_code == 200:
            return response.json() # Retorna o dicionário com comandos (ex: {'comando': 'ligar'})
    except Exception:
        pass
    return None

# =============================================================================
# 2. AMBIENTE (AGORA SINUOSO COM 6 OBSTÁCULOS)
# =============================================================================
def create_env(length=25.0):
    p.loadURDF("plane.urdf")
   
    # Configurações da pista sinuosa
    amplitude = 1.5   # O quão "larga" é a curva (sinuosidade leve)
    frequency = 0.15  # Frequência da curva
    segments = 60     # Quantidade de segmentos de parede
    track_width = 5.0 # Largura da pista (distância entre paredes)

    # Criação das Paredes Sinuosas (Segmentadas)
    col_wall_segment = p.createCollisionShape(p.GEOM_BOX, halfExtents=[0.1, 0.6, 0.5])
    vis_wall_segment = p.createVisualShape(p.GEOM_BOX, halfExtents=[0.1, 0.6, 0.5], rgbaColor=[0.6,0.6,0.6,1])
    
    for i in range(segments):
        y = (i / segments) * length
        # Curva central baseada em seno
        x_center = amplitude * math.sin(frequency * y)
        
        # Ângulo da parede (derivada do seno para rotacionar a parede)
        angle = math.atan(amplitude * frequency * math.cos(frequency * y))
        orn = p.getQuaternionFromEuler([0, 0, angle])

        # Parede Esquerda
        p.createMultiBody(vis_wall_segment, col_wall_segment, 
                         basePosition=[x_center + (track_width/2), y, 0.5], 
                         baseOrientation=orn)
        # Parede Direita
        p.createMultiBody(vis_wall_segment, col_wall_segment, 
                         basePosition=[x_center - (track_width/2), y, 0.5], 
                         baseOrientation=orn)

    # 6 OBSTÁCULOS (Distribuídos ao longo da pista)
    obs_vis = p.createVisualShape(p.GEOM_BOX, halfExtents=[0.4, 0.4, 0.5], rgbaColor=[1,0,0,1])
    obs_col = p.createCollisionShape(p.GEOM_BOX, halfExtents=[0.4, 0.4, 0.5])
    
    # Coordenadas calculadas para ficarem na pista mas exigirem desvio
    # [Deslocamento lateral em relação ao centro da curva, Posição Y]
    obstacles_config = [
        [0.5, 3.0],   # Obstáculo 1 (Leve direita)
        [-0.5, 6.0],  # Obstáculo 2 (Leve esquerda)
        [0.8, 9.0],   # Obstáculo 3
        [-0.8, 12.0], # Obstáculo 4
        [0.8, 15.0],  # Obstáculo 5 (Centro - difícil!)
        [1.0, 18.0]   # Obstáculo 6
    ]

    for offset, y_pos in obstacles_config:
        # Calcula o X base na curva + o offset
        x_base = amplitude * math.sin(frequency * y_pos)
        p.createMultiBody(obs_vis, obs_col, basePosition=[x_base + offset, y_pos, 0.5])

    # Linha de Chegada (Longe, no final da pista)
    create_finish_line(y_pos=length - 1.0)

def create_finish_line(y_pos):
    """Cria um padrão quadriculado no chão na posição Y especificada."""
    rows = 2
    cols = 10
    size = 0.5
    half_size = size / 2
    
    white_visual = p.createVisualShape(p.GEOM_BOX, halfExtents=[half_size, half_size, 0.001], rgbaColor=[1, 1, 1, 1])
    black_visual = p.createVisualShape(p.GEOM_BOX, halfExtents=[half_size, half_size, 0.001], rgbaColor=[0.1, 0.1, 0.1, 1])
    
    # Ajusta X para centralizar na curva final
    start_x = -2.5 
    
    for r in range(rows):
        for c in range(cols):
            x = start_x + (c * size) + half_size
            y = y_pos + (r * size)
            if (r + c) % 2 == 0: vis_id = black_visual
            else: vis_id = white_visual
            p.createMultiBody(baseVisualShapeIndex=vis_id, basePosition=[x, y, 0.002])

# =============================================================================
# 3. SENSORES
# =============================================================================
def get_sensors(robot_id):
    pos, orn = p.getBasePositionAndOrientation(robot_id)
    rot_mat = p.getMatrixFromQuaternion(orn)
    fwd = np.array([rot_mat[0], rot_mat[3], rot_mat[6]])
    left = np.array([rot_mat[1], rot_mat[4], rot_mat[7]])
   
    start = np.array(pos) + np.array([0,0,0.2])
    ray_len = 5.0
   
    dirs = [fwd+left, fwd+left*0.5, fwd, fwd-left*0.5, fwd-left]
    ends = [start + d * ray_len for d in dirs]
   
    results = p.rayTestBatch([start]*5, ends)
    dists = []
    p.removeAllUserDebugItems()
   
    for i, res in enumerate(results):
        hit = res[2]
        dist = hit * ray_len
        dists.append(dist)
        color = [0,1,0] if dist > 1.8 else [1,0,0]
        p.addUserDebugLine(start, start + (ends[i]-start)*hit, color, 2)
       
    left_avg = min(dists[0], dists[1])
    center = dists[2]
    right_avg = min(dists[3], dists[4])
   
    return left_avg, center, right_avg

# =============================================================================
# 4. MAIN
# =============================================================================
def main():
    create_mobile_robot_4wd()
   
    p.connect(p.GUI)
    p.configureDebugVisualizer(p.COV_ENABLE_GUI, 0)
    p.setAdditionalSearchPath(pybullet_data.getDataPath())
    p.resetSimulation()
    p.setGravity(0, 0, -9.8)
    
    # Aumentei o comprimento total da pista para caber 6 obstáculos
    TRACK_LENGTH = 22.0
    create_env(length=TRACK_LENGTH)
   
    start_orn = p.getQuaternionFromEuler([0, 0, 1.57]) # 90 graus (olhando pra frente no Y)
    robot_id = p.loadURDF("mobile_robot_4wd.urdf", basePosition=[0,0,0.2], baseOrientation=start_orn)
   
    # PARÂMETROS
    base_speed = 30.0 
    Kp = 8.0
    obstacle_threshold = 2.0 
    wall_balance_threshold = 1.8 
   
    print("Iniciando 'The Good 1B' - Final Version (Node-RED + Pista Sinuosa)")
    print("6 Obstáculos | Conectando a", NODE_RED_URL)
   
    logs = []
    success = False
    start_time = time.time()
    
    # Contador para envio ao Node-RED (não enviar a cada frame para não pesar)
    frame_count = 0 
    
    # --- CONTROLE REVERSO: Começa desligado (Segurança) ---
    robo_ativo = False
    
    while p.isConnected():
        pos, _ = p.getBasePositionAndOrientation(robot_id)
        y_current = pos[1]
       
        # Verifica Chegada (ajustada para o novo tamanho da pista)
        if y_current > (TRACK_LENGTH - 2.0):
            end_time = time.time()
            total_time = end_time - start_time
            print(f"CHEGADA ALCANÇADA em {total_time:.1f} segundos!")
            success = True
            
            # Envia status final para Node-RED
            send_to_node_red({
                "status": "completed", 
                "total_time": total_time,
                "final_pos_y": y_current
            })
            break
            
        d_left, d_center, d_right = get_sensors(robot_id)
       
        # LÓGICA DE CONTROLE (SEU CÓDIGO ORIGINAL - INTOCADO)
        if d_center < obstacle_threshold:
            if d_left > d_right + 0.3:
                v_left = -3 
                v_right = 12 
            else:
                v_left = 12 
                v_right = -3 
        else:
            if d_left < wall_balance_threshold or d_right < wall_balance_threshold:
                error = (d_right - d_left)
                error = np.clip(error, -2.5, 2.5) 
                steer = Kp * error
                v_left = base_speed + steer
                v_right = base_speed - steer
            else:
                speed_boost = 1.3 
                v_left = base_speed * speed_boost
                v_right = base_speed * speed_boost
           
        max_speed = 25.0
        v_left = np.clip(v_left, -max_speed, max_speed)
        v_right = np.clip(v_right, -max_speed, max_speed)
        
        
        # --- COMUNICAÇÃO NODE-RED E CONTROLE REVERSO (START/STOP) ---
        # Movemos para CÁ, antes de mandar força pros motores
        frame_count += 1
        if frame_count % 10 == 0:
            payload = {
                "timestamp": current_time,
                "position": {"x": pos[0], "y": pos[1]},
                "sensors": {"L": float(d_left), "C": float(d_center), "R": float(d_right)},
                "motors": {"vL": float(v_left), "vR": float(v_right)},
                # Envia o status: 'running' só se estiver ativo
                "status": "running" if robo_ativo else "stopped"
            }
            
            # Envia e Recebe Resposta (Comando)
            resposta_servidor = send_to_node_red(payload)
            
            # Se houver comando na resposta, atualiza a variável robo_ativo
            if resposta_servidor and 'comando' in resposta_servidor:
                if resposta_servidor['comando'] == 'ligar':
                    robo_ativo = True
                elif resposta_servidor['comando'] == 'desligar':
                    robo_ativo = False

        # --- FREIO DE MÃO (SEGURANÇA) ---
        # Se robo_ativo for False, ignoramos o cálculo lá de cima e zeramos tudo
        if not robo_ativo:
            v_left = 0
            v_right = 0
        
        # --- COMANDO MOTORES (AGORA USA A VELOCIDADE JÁ FILTRADA PELO BOTÃO) ---
        p.setJointMotorControlArray(robot_id, [0, 2], p.VELOCITY_CONTROL, 
                                  targetVelocities=[v_left, v_left], forces=[50,50]) 
        p.setJointMotorControlArray(robot_id, [1, 3], p.VELOCITY_CONTROL, 
                                  targetVelocities=[v_right, v_right], forces=[50,50]) 
       
        p.stepSimulation()
       
        p.resetDebugVisualizerCamera(cameraDistance=4, cameraYaw=0, cameraPitch=-60, cameraTargetPosition=pos)
        
        current_time = time.time() - start_time

        # --- LOGGING LOCAL ---
        logs.append({
            'x': pos[0], 'y': pos[1], 
            'dL': d_left, 'dC': d_center, 'dR': d_right,
            'vL': v_left, 'vR': v_right,
            'time': current_time
        })

    p.disconnect()
   
    # --- GRÁFICOS ---
    if success:
        df = pd.DataFrame(logs)
        df.to_csv('gauntlet_log_sinuoso.csv', index=False)
       
        plt.figure(figsize=(15, 10))
       
        plt.subplot(2, 2, 1)
        plt.plot(df['x'], df['y'], 'b-', linewidth=2, label='Robô')
        plt.title('Trajetória na Pista Sinuosa (6 Obstáculos)')
        plt.axis('equal')
        plt.legend()
       
        plt.subplot(2, 2, 2)
        plt.plot(df['time'], df['dL'], 'g--', label='Esquerda')
        plt.plot(df['time'], df['dC'], 'r-', label='Centro')
        plt.plot(df['time'], df['dR'], 'b--', label='Direita')
        plt.axhline(y=obstacle_threshold, color='orange', linestyle=':', label='Threshold')
        plt.title('Sensores vs Tempo')
        plt.legend()
       
        plt.subplot(2, 2, 3)
        plt.plot(df['time'], df['vL'], 'g-', label='Esq')
        plt.plot(df['time'], df['vR'], 'b-', label='Dir')
        plt.title('Velocidades')
        plt.legend()
        
        plt.subplot(2, 2, 4)
        stats_text = f"""FINAL VERSION - NODE RED INTEGRATED
        
Tempo: {df['time'].iloc[-1]:.1f}s
Distância: {np.sum(np.sqrt(np.diff(df['x'])**2 + np.diff(df['y'])**2)):.1f}m
Obstáculos: 6
Conexão: Node-RED (HTTP)
Status: SUCESSO
"""
        plt.text(0.1, 0.5, stats_text, fontsize=12)
        plt.axis('off')
       
        plt.tight_layout()
        plt.show()

if __name__ == "__main__":
    main()
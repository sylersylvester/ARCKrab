import can
import time
"""
DO NOT EDIT
"""

# User settings 
CHANNEL = "can0"
MOTOR_ID = 1
BAUD_RATE = 1000000
CMD_RATE = 50
DURATION = 0
V_DES = 6.28 # rad/s
KD = 0.5
KP = 0
T_FF = 0
P_DES = 0

# MIT Ranges for AK60-6
P_MIN, P_MAX = -12.56, 12.56
V_MIN, V_MAX = -60.0, 60.0
T_MIN, T_MAX = -12.0, 12.0
KP_MIN, KP_MAX = 0.0, 500.0
KD_MIN, KD_MAX = 0.0, 5.0

def float_to_uint(x, x_min, x_max, bits):
    # Linear map
    if x < x_min: x = x_min
    if x > x_max: x = x_max
    span = x_max - x_min
    return int((x - x_min) * ((1 << bits) - 1) / span)


#### Test this before sending to motor
def pack_mit_payload(v_des=6, kd=0.5, t_ff=0.0, kp=0.0, p_des=0.0): 
    """
    MIT payload (8 bytes)
    [0] KP_hi8
    [1] KP_lo4 | KD_hi4
    [2] KD_lo8
    [3] P_hi8
    [4] P_lo8
    [5] V_hi8
    [6] V_lo4 | T_hi4
    [7] T_lo8
    """
    p_int = float_to_uint(p_des, P_MIN, P_MAX, 16)
    v_int = float_to_uint(v_des, V_MIN, V_MAX, 12)
    kp_int = float_to_uint(kp, KP_MIN, KP_MAX, 12)
    kd_int = float_to_uint(kd, KD_MIN, KD_MAX, 12)
    t_int = float_to_uint(t_ff, T_MIN, T_MAX, 12)

    data = bytearray(8)
    data[0] = (kp_int >> 4) & 0xFF
    data[1] = ((kp_int & 0xF) << 4) | ((kd_int >> 8) & 0xF)
    data[2] = kd_int & 0xFF
    data[3] = (p_int >> 8) & 0xFF
    data[4] = p_int & 0xFF
    data[5] = (v_int >> 4) & 0xFF
    data[6] = ((v_int & 0xF) << 4) | ((t_int >> 8) & 0xF)
    data[7] = t_int & 0xFF
    return bytes(data)



def main():
    # Extended ID per spec
    ext_id = (8 << 8) | (MOTOR_ID & 0xFF)

    # Open SocketCAN bus
    bus = can.interface.Bus(bustype="socketcan", channel=CHANNEL)

    payload = pack_mit_payload(v_des=V_DES, kd=KD, t_ff=T_FF, kp=KP, p_des=P_DES)

    period = 1.0 / CMD_RATE
    t_end = time.perf_counter() + DURATION if DURATION > 0 else float("inf")

    try:
        while time.perf_counter() < t_end:
            msg = can.Message(arbitration_id=ext_id, is_extended_id=True, data=payload)
            bus.send(msg, timeout=0.01)
            time.sleep(period)
    except KeyboardInterrupt:
        pass
    except can.CanError as e:
        time.sleep(0.002)
    finally:
        try:
            if bus is not None:
                bus.shutdown()
        except Exception:
            pass

if __name__ == "__main__":
    # main()if __name__ == "__main__":
    main()
    # payload = pack_mit_velocity(6, kd=2, t_ff=0, kp=0, p_des=0)
    # print(" ".join(f"{b:02X}" for b in payload))
    # ext_id = (8 << 8) | (MOTOR_ID & 0xFF)
    # print(f"ext_id = {ext_id:04X}")  # Output: ext_id = 0801

# Going to use
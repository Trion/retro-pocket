"""One list of every part: reference -> symbol, value, footprint, LCSC number, nets, sheet position."""
R6 = 'Resistor_SMD:R_0603_1608Metric'; C6 = 'Capacitor_SMD:C_0603_1608Metric'; C8 = 'Capacitor_SMD:C_0805_2012Metric'
LCSC = {'1k': 'C21190', '2.4k': 'C22940', '5.1k': 'C23186', '10k': 'C25804', '22k': 'C31850', '75k': 'C23242',
        '82k': 'C23254', '100k': 'C25803', '10nF': 'C57112', '100nF': 'C14663', '10uF': 'C19702', '22uF': 'C45783'}
P = {}
def add(ref, sym, val, fp, lcsc, nets, x, y, rot=0):
    P[ref] = dict(sym=sym, val=val, fp=fp, lcsc=lcsc, nets={str(k): v for k, v in nets.items()}, x=x, y=y, rot=rot)
def rc(ref, val, a, b, x, y):
    fp = R6 if ref[0] == 'R' else C8 if val == '22uF' else C6
    add(ref, 'Device:R' if ref[0] == 'R' else 'Device:C', val, fp, LCSC[val], {1: a, 2: b}, x, y, 90)
G = 'GND'
# ---- USB-C charger
add('J1', 'Connector:USB_C_Receptacle_USB2.0_16P', 'TYPE-C-31-M-12', 'Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12', 'C165948',
    {**{k: 'VBUS' for k in ('A4', 'A9', 'B4', 'B9')}, **{k: G for k in ('A1', 'A12', 'B1', 'B12', 'SH')}, 'A5': 'CC1', 'B5': 'CC2',
     **{k: None for k in ('A6', 'A7', 'A8', 'B6', 'B7', 'B8')}}, 35.56, 55.88)
rc('R1', '5.1k', 'CC1', G, 38.1, 91.44); rc('R2', '5.1k', 'CC2', G, 38.1, 97.79); rc('C1', '10uF', 'VBUS', G, 38.1, 104.14)
add('U1', 'Battery_Management:TP4056-42-ESOP8', 'TP4056', 'Package_SO:SOIC-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.3mm', 'C16581',
    {1: G, 2: 'PROG', 3: G, 4: 'VBUS', 5: 'BAT+', 6: 'FULL', 7: 'CHRG', 8: 'VBUS', 9: G}, 114.3, 50.8)
rc('R3', '2.4k', 'PROG', G, 114.3, 83.82); rc('C2', '10uF', 'BAT+', G, 114.3, 90.17)
rc('R4', '1k', 'CHRG', 'LEDR', 114.3, 96.52); add('D3', 'Device:LED', 'RED', 'LED_SMD:LED_0603_1608Metric', 'C2286', {1: 'LEDR', 2: 'VBUS'}, 114.3, 102.87)
rc('R5', '1k', 'FULL', 'LEDG', 114.3, 109.22); add('D4', 'Device:LED', 'GREEN', 'LED_SMD:LED_0603_1608Metric', 'C84267', {1: 'LEDG', 2: 'VBUS'}, 114.3, 115.57)
# ---- battery plug (the battery has its own protection circuit)
add('J2', 'Connector_Generic:Conn_01x02', 'BATTERY', 'Connector_JST:JST_PH_S2B-PH-K_1x02_P2.00mm_Horizontal', 'C173752', {1: 'BAT+', 2: G}, 190.5, 45.72)
# ---- power path and switch
add('D1', 'Device:D_Schottky', 'SS34', 'Diode_SMD:D_SMA', 'C8678', {1: 'VIN', 2: 'VBUS'}, 38.1, 142.24)
add('Q1', 'Transistor_FET:AO3401A', 'AO3401A', 'Package_TO_SOT_SMD:SOT-23', 'C15127', {1: 'VBUS', 2: 'VIN', 3: 'BAT+'}, 38.1, 162.56)
rc('R8', '10k', 'VBUS', G, 38.1, 177.8); rc('C4', '10uF', 'VIN', G, 38.1, 184.15)
add('Q2', 'Transistor_FET:AO3401A', 'AO3401A', 'Package_TO_SOT_SMD:SOT-23', 'C15127', {1: 'PGATE', 2: 'VIN', 3: 'VSW'}, 114.3, 149.86)
add('SW12', 'Switch:SW_SPDT', 'POWER', 'Button_Switch_SMD:SW_SPDT_Shouhan_MSK12C02', 'C431540', {1: None, 2: G, 3: 'SWON'}, 114.3, 170.18)
rc('R9', '100k', 'VIN', 'PGATE', 114.3, 180.34); rc('C5', '100nF', 'VIN', 'PGATE', 114.3, 186.69); rc('R10', '10k', 'PGATE', 'SWON', 114.3, 193.04)
# ---- 5 V booster
add('U3', 'Regulator_Switching:MT3608', 'MT3608', 'Package_TO_SOT_SMD:SOT-23-6', 'C84817', {1: 'LX', 2: G, 3: 'FB', 4: 'VSW', 5: 'VSW', 6: None}, 190.5, 144.78)
add('L1', 'Device:L', '10uH', 'Inductor_SMD:L_Changjiang_FNR4030S', 'C167879', {1: 'VSW', 2: 'LX'}, 190.5, 165.1, 90)
add('D2', 'Device:D_Schottky', 'SS34', 'Diode_SMD:D_SMA', 'C8678', {1: '+5V', 2: 'LX'}, 190.5, 171.45)
rc('R11', '75k', '+5V', 'FB', 190.5, 177.8); rc('R12', '10k', 'FB', G, 190.5, 184.15); rc('C6', '22uF', 'VSW', G, 190.5, 190.5)
rc('C7', '22uF', '+5V', G, 190.5, 196.85); rc('C8', '22uF', '+5V', G, 190.5, 203.2)
# ---- Luckfox Pico module
LF = {1: None, 2: None, 3: G, 4: 'UP', 5: 'AMP_EN', 6: 'VOL_UP', 7: 'VOL_DN', 8: G, 9: 'DSM_P', 10: 'DSM_N', 11: 'LCD_DC', 12: 'LCD_CS', 13: G, 14: 'LCD_SCL',
      15: 'LCD_SDA', 16: 'LCD_RST', 17: 'LCD_BL', 18: G, 19: 'MENU', 20: 'A', 21: 'LEFT', 22: 'B', 23: G, 24: 'DOWN', 25: 'SELECT', 26: 'RIGHT', 27: 'START', 28: G,
      29: None, 30: None, 31: None, 32: 'BAT_ADC', 33: G, 34: None, 35: None, 36: '+3V3', 37: None, 38: G, 39: '+5V', 40: None}
add('U5', 'retro_pocket:Luckfox_Pico', 'Luckfox Pico', 'retro_pocket:Luckfox_Pico_Socket', 'C2905423', LF, 281.94, 71.12)
add('J3', 'Connector_Generic:Conn_01x08', '1.54in ST7789 screen', 'retro_pocket:Screen_1.54_ST7789', 'C42431840',
    {1: G, 2: '+3V3', 3: 'LCD_SCL', 4: 'LCD_SDA', 5: 'LCD_RST', 6: 'LCD_DC', 7: 'LCD_CS', 8: 'LCD_BL'}, 281.94, 124.46)
rc('C9', '10uF', '+3V3', G, 281.94, 146.05); rc('C10', '100nF', '+3V3', G, 281.94, 152.4)
rc('R13', '22k', 'VSW', 'BAT_ADC', 281.94, 158.75); rc('R14', '10k', 'BAT_ADC', G, 281.94, 165.1); rc('C11', '100nF', 'BAT_ADC', G, 281.94, 171.45)
rc('R15', '1k', '+3V3', 'LEDP', 281.94, 177.8); add('D5', 'Device:LED', 'GREEN', 'LED_SMD:LED_0603_1608Metric', 'C84267', {1: G, 2: 'LEDP'}, 281.94, 184.15)
# ---- sound
add('U4', 'Amplifier_Audio:PAM8302AAS', 'PAM8302AASCR', 'Package_SO:MSOP-8_3x3mm_P0.65mm', 'C113367',
    {1: 'AMP_EN', 2: None, 3: 'IN+', 4: 'IN-', 5: 'SPK+', 6: '+5V', 7: G, 8: 'SPK-'}, 190.5, 228.6)
add('J4', 'Connector_Generic:Conn_01x02', 'SPEAKER 8 ohm', 'retro_pocket:Speaker_Pads', '', {1: 'SPK+', 2: 'SPK-'}, 190.5, 256.54)
rc('R16', '1k', 'DSM_P', 'AP', 38.1, 212.09); rc('C12', '10nF', 'AP', G, 38.1, 218.44); rc('C13', '100nF', 'AP', 'BP', 38.1, 224.79); rc('R17', '82k', 'BP', 'IN+', 38.1, 231.14)
rc('R18', '1k', 'DSM_N', 'AN', 114.3, 212.09); rc('C14', '10nF', 'AN', G, 114.3, 218.44); rc('C15', '100nF', 'AN', 'BN', 114.3, 224.79); rc('R19', '82k', 'BN', 'IN-', 114.3, 231.14)
rc('R20', '100k', 'AMP_EN', G, 38.1, 243.84); rc('C16', '10uF', '+5V', G, 114.3, 243.84); rc('C17', '100nF', '+5V', G, 114.3, 250.19)
# ---- buttons
for i, (r, n) in enumerate((('SW1', 'UP'), ('SW2', 'DOWN'), ('SW3', 'LEFT'), ('SW4', 'RIGHT'), ('SW5', 'A'), ('SW6', 'B'), ('SW7', 'SELECT'), ('SW8', 'START'), ('SW9', 'VOL_UP'), ('SW10', 'VOL_DN'), ('SW11', 'MENU'))):
    add(r, 'Switch:SW_Push', n, 'Button_Switch_SMD:SW_Push_1P1T_XKB_TS-1187A', 'C318884', {1: n, 2: G}, 363.22, 43.18 + i * 12.7)
for i in range(4): add(f'H{i+1}', 'Mechanical:MountingHole_Pad', 'M2.5', 'MountingHole:MountingHole_2.7mm_M2.5_Pad_TopBottom', '', {1: G}, 345.44 + i * 12.7, 198.12)
FLAGS = {'GND': (281.94, 200.66), 'VBUS': (281.94, 207.01), 'VIN': (281.94, 219.71), 'VSW': (281.94, 226.06), '+5V': (281.94, 232.41)}
BLOCKS = [('USB-C CHARGING PORT', 12.7, 22.86, 76.2, 127), ('LITHIUM CHARGER 500 mA', 78.74, 22.86, 152.4, 127), ('PROTECTED BATTERY', 154.94, 22.86, 231.14, 127),
          ('POWER PATH: USB or battery', 12.7, 129.54, 76.2, 200.66), ('ON/OFF SWITCH', 78.74, 129.54, 152.4, 200.66), ('5 V BOOSTER (5.1 V)', 154.94, 129.54, 231.14, 209.55),
          ('SOUND: chip output pins 9 and 10 -> filter -> amplifier -> speaker', 12.7, 203.2, 152.4, 266.7), ('AMPLIFIER', 154.94, 212.09, 231.14, 266.7),
          ('LUCKFOX PICO + SCREEN + BATTERY LEVEL', 233.68, 22.86, 330.2, 243.84), ('BUTTONS (pull-ups inside the chip)', 332.74, 22.86, 406.4, 182.88), ('SCREW HOLES', 332.74, 185.42, 406.4, 207.01)]

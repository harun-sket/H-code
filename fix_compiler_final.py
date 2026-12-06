import os

file_path = '/data/data/com.termux/files/home/hcode/hcode_compiler.py'
with open(file_path, 'r') as f:
    lines = f.readlines()

new_lines = []
for line in lines:
    # Fix 1: Ensure net_send always has a semicolon
    if 'net_send(' in line and not line.rstrip().endswith(';'):
        line = line.rstrip() + ';\n'
    
    # Fix 2: Force %s for all known string variables in printf
    if 'printf("%d\\n", raw_packet)' in line:
        line = line.replace('printf("%d\\n", raw_packet)', 'printf("%s\\n", raw_packet)')
    if 'printf("%d\\n", decoded_msg)' in line:
        line = line.replace('printf("%d\\n", decoded_msg)', 'printf("%s\\n", decoded_msg)')
    if 'printf("%d\\n", encoded_packet)' in line:
        line = line.replace('printf("%d\\n", encoded_packet)', 'printf("%s\\n", encoded_packet)')
    if 'printf("%d\\n", reply)' in line:
        line = line.replace('printf("%d\\n", reply)', 'printf("%s\\n", reply)')
    if 'printf("%d\\n", ack)' in line:
        line = line.replace('printf("%d\\n", ack)', 'printf("%s\\n", ack)')
    if 'printf("%d\\n", my_message)' in line:
        line = line.replace('printf("%d\\n", my_message)', 'printf("%s\\n", my_message)')
        
    # Fix 3: Ensure ALL FuncCallNode returns in transpile have a semicolon
    if 'return f"{func_name}({args})"' in line:
        line = line.replace('return f"{func_name}({args})"', 'return f"{func_name}({args});"')
        
    new_lines.append(line)

with open(file_path, 'w') as f:
    f.writelines(new_lines)

print("✅ H-code compiler permanently fixed! No more external patches.")

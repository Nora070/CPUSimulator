# Computer Org Final Project
# Nora Humfeld
# Dec 4, 2025

MEMORY = 1024
memory = [0] * MEMORY  # initialize memory with zeros

#ONLY THING TO CHANGE. SET FILE NAME HERE
filename = "Encoded1.txt"            
            
MEMORY_SIZE = 1024   # number of words / instruction lines
memory = [None] * MEMORY_SIZE

def load_program(filename):
    with open(filename, "r") as f:
        address = 0
        for line in f:
            line = line.strip()        # remove newline (\n)
            if line == "":             # skip blank lines if any
                continue
            memory[address] = line     # store raw hex string at this index
            address += 1

load_program(filename)
print(memory) #to test loading of memory

class CPU:
    def __init__(self):
        """Initialize CPU components"""
        self.registers = [0] * 32  # 32 registers, all start at 0
        self.pc = 0                # Program counter starts at 0
        self.cycle = 0             # Track cycle count, number of instructions executed
        
    def fetch(self):
        """Fetch instruction from memory"""
        instruction = memory[self.pc]
        return int(instruction, 16)  # Convert from string to int
    
    def sign_extend_16(self, value):
        """Convert 16-bit value to signed 32-bit"""
        if value >= 32768:
            return value - 65536
        else:
            return value
    
    def execute(self, instruction):
        """Decode and execute in one step"""
        # Always decode opcode first
        opcode = (instruction >> 26) & 0x3F
        
        # R-type instructions (opcode = 0)
        if opcode == 0x00:
            # Decode R-type fields
            rs = (instruction >> 21) & 0x1F
            rt = (instruction >> 16) & 0x1F
            rd = (instruction >> 11) & 0x1F
            shamt = (instruction >> 6) & 0x1F
            funct = instruction & 0x3F
            
            # Execute based on funct
            if funct == 0x20:  # ADD
                self.registers[rd] = self.registers[rs] + self.registers[rt]
            elif funct == 0x22:  # SUB
                self.registers[rd] = self.registers[rs] - self.registers[rt]
            elif funct == 0x24:  # AND
                self.registers[rd] = self.registers[rs] & self.registers[rt]
            elif funct == 0x25:  # OR
                self.registers[rd] = self.registers[rs] | self.registers[rt]
            
            self.pc += 1
        
        # I-type instructions
        else:
            # Decode I-type fields
            rs = (instruction >> 21) & 0x1F
            rt = (instruction >> 16) & 0x1F
            immediate = instruction & 0xFFFF
            
            if opcode == 0x08:  # ADDI
                imm = self.sign_extend_16(immediate)
                self.registers[rt] = self.registers[rs] + imm
                self.pc += 1
                
            elif opcode == 0x23:  # LW
                imm = self.sign_extend_16(immediate)
                address = self.registers[rs] + imm  # Remove // 4 because memory is word addressed
                if address >= 0 and address < MEMORY_SIZE and memory[address] is not None:
                    self.registers[rt] = memory[address]
                else:
                    self.registers[rt] = 0
                self.pc += 1
    
            elif opcode == 0x2B:  # SW
                imm = self.sign_extend_16(immediate)
                address = self.registers[rs] + imm  # Remove // 4
                if address >= 0 and address < MEMORY_SIZE:
                    memory[address] = self.registers[rt]
                self.pc += 1
                
            elif opcode == 0x04:  # BEQ
                if self.registers[rs] == self.registers[rt]:
                    offset = self.sign_extend_16(immediate)
                    self.pc = self.pc + 1 + offset
                else:
                    self.pc += 1
    
    def print_state(self, instruction, cycle):
        """Print current CPU state in required format"""
        # Decode opcode to get instruction name
        opcode = (instruction >> 26) & 0x3F
        funct = instruction & 0x3F
        
        # Determine instruction name
        if opcode == 0x00:
            if funct == 0x20:
                instr_name = "ADD"
            elif funct == 0x22:
                instr_name = "SUB"
            elif funct == 0x24:
                instr_name = "AND"
            elif funct == 0x25:
                instr_name = "OR"
            else:
                instr_name = "UNKNOWN"
        elif opcode == 0x08:
            instr_name = "ADDI"
        elif opcode == 0x23:
            instr_name = "LW"
        elif opcode == 0x2B:
            instr_name = "SW"
        elif opcode == 0x04:
            instr_name = "BEQ"
        else:
            instr_name = "UNKNOWN"
        
        # Print in required format
        print(f"Cycle {cycle}: PC=0x{self.pc:04X} IR=0x{instruction:08X} ({instr_name})")
        print(f"Registers: $t0={self.registers[8]}, $t1={self.registers[9]}, $t2={self.registers[10]}, $zero={self.registers[0]}")
        print(f"Memory[PC={self.pc}]: 0x{instruction:08X}")
        print()
    
    def run(self):
        """Main execution loop"""
        print("=== Starting CPU Simulation ===\n")
        
        for i in range(100):  # Max 100 instructions
            if self.pc >= len(memory) or memory[self.pc] is None:
                break
            
            self.cycle += 1  # Increment cycle counter
            
            # Fetch
            instruction = self.fetch()
            
            # Execute
            self.execute(instruction)
            
            # Print state (THIS is what prints the instruction names!)
            self.print_state(instruction, self.cycle)
        
        print("=== Final State ===")
        print(f"Total cycles: {self.cycle}")
        print(f"Final PC: 0x{self.pc:04X}")
        print(f"$t0={self.registers[8]}, $t1={self.registers[9]}, $t2={self.registers[10]}")
        print(f"Memory[PC={self.pc}]: 0x{instruction:08X}")
        
        
# Main program

# Load program into memory
load_program(filename)
    
# Create CPU and run
cpu = CPU()
cpu.run()
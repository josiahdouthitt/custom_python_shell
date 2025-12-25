import sys
import os
import shutil
import subprocess

builtin_types = ["type", "echo", "exit", "history", "pwd", "cd"]
PATH = os.getenv("PATH", "")
paths = PATH.split(":")

history_list = []

def find_exec(cmd):
    for path in paths:
        full_path = f"{path}/{cmd}"
        try:
            with open(full_path):
                if os.access(full_path, os.X_OK):
                    return full_path
        except FileNotFoundError:
            continue
    return None

def smart_split(user_input):
    result = []
    current = ""
    in_quotes = False
    in_double_quotes = False
    backslash = False

    for char in user_input:
        if backslash:
            if in_double_quotes and (char != "\\" and char != '"'):
                current += "\\"
            current += char
            backslash = False
        elif char == "\\" and not in_quotes and not backslash:
            backslash = True
        elif char == "'" and not in_double_quotes:
            in_quotes = not in_quotes
        elif char == '"' and not in_quotes:
            in_double_quotes = not in_double_quotes
        elif char == " " and not in_quotes and not in_double_quotes:
            if current:
                result.append(current)
                current = ""
        else:
            current += char
    result.append(current)
    return result

def echo(user_input):
    split = smart_split(user_input)
    output = " ".join(split)
    print(output)

def get_type(user_input):
    if user_input.strip() in builtin_types:
        print(f"{user_input} is a shell builtin")
        return
    path_variable = os.getenv("PATH")
    split_paths = path_variable.split(os.pathsep)
    for path in split_paths:
        full_path = os.path.join(path, user_input)
        if os.path.isfile(full_path) and os.access(full_path, os.X_OK):
            print(f"{user_input} is {full_path}")
            return
    print(f"{user_input}: not found")

def execute_command(command):
    args = smart_split(command)
    path = shutil.which(args[0])
    if path:
        subprocess.run(args)
    else:
        print(f"{args[0]}: not found")

def store_history(user_input):
    history_list.append(user_input)

def get_history(command):
    args = smart_split(command)
    if len(args) > 1:
        n = int(args[1]) - 1
        output_history = history_list[-n:]
        for i, line in enumerate(output_history):
            print(f"\t{len(history_list) - n + i + 1} {line}")
    else:
        for i, line in enumerate(history_list):
            print(f"\t{i + 1} {line}")
    print(f"\t{len(history_list) + 1} {command}")

def main():
    
    while 1:
        sys.stdout.write("$ ")
        command = input()
        args = smart_split(command)
        
        if command.startswith("exit"):
            sys.exit()
        elif command.startswith("pwd"):
            print(os.getcwd())
        elif command.startswith("cd"):
            if len(args) > 1:
                try:
                    if args[1] == "~":
                        os.chdir(os.environ.get('HOME'))
                    else:
                        os.chdir(args[1])
                except OSError:
                    print(f"cd: {args[1]}: No such file or directory")
        elif command.startswith("history"):
            get_history(command)
        elif command.startswith("echo"):
            echo(command.replace("echo ", "", 1))
        elif command.startswith("type"):
            get_type(command.replace("type ", "", 1))
        else:
            execute_command(command)
        store_history(command)

if __name__ == "__main__":
    main()

import os
import sys
import subprocess
import shutil
import shlex

_previous_dir = None

def exit_cmd(*args):
    code = int(args[0]) if args else 0
    sys.exit(code)

def echo_cmd(*args):
    print(" ".join(args))

def pwd_cmd(*args):
    print(os.getcwd())

def check_command_type(command):
    if command in builtins:
        print(f"{command} is a shell builtin")
        return
    exe = shutil.which(command)
    if exe:
        print(f"{command} is {exe}")
    else:
        print(f"{command}: not found")


def change_dir(*args):
    home = os.environ.get("HOME", "")

    if not args:
        target = home
    else:
        raw = args[0]
        if raw == "~":
            target = home
        elif raw.startswith("~/"):
            target = os.path.join(home, raw[2:])
        else:
            target = os.path.expanduser(raw)

    try:
        os.chdir(target)
    except FileNotFoundError:
        print(f"cd: {target}: No such file or directory")
    except NotADirectoryError:
        print(f"cd: {target}: Not a directory")
    except PermissionError:
        print(f"cd: {target}: Permission denied")
    except Exception as e:
        print(f"cd: {target}: {e}")


builtins = {
    "exit": exit_cmd,
    "echo": echo_cmd,
    "type": lambda *args: check_command_type(args[0]) if args else print("type: missing operand"),
    "pwd": pwd_cmd,
    "cd": change_dir,
}

def main():
    while True:
        try:
            sys.stdout.write("$ ")
            sys.stdout.flush()

            line = sys.stdin.readline()
            if not line:          
                print()
                break
            line = line.strip()
            if not line:
                continue

            try:
                command_args = shlex.split(line, posix=True)
            except ValueError as e:
                print(f"parse error: {e}")
                continue

            if not command_args:
                continue

            command = command_args[0]
            args = command_args[1:]

            if command in builtins:
                builtins[command](*args)
                continue

            exe = shutil.which(command)
            if exe:
                try:
                    subprocess.run(command_args)
                except Exception as e:
                    print(f"error running {command}: {e}")
            else:
                print(f"{command}: command not found")

        except KeyboardInterrupt:
            print()
            continue

if __name__ == "__main__":
    main()

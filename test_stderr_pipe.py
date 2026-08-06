import subprocess
import os
import tempfile
import shlex

def _parse_pipeline(cmd_str: str):
    posix = os.name != 'nt'
    commands = []
    current_cmd = []
    in_single = False
    in_double = False
    escape = False
    unsupported_ops = {'>', '<', '&', ';'}
    for i, char in enumerate(cmd_str):
        if escape:
            current_cmd.append(char)
            escape = False
            continue
        if char == '\\' and posix:
            escape = True
            current_cmd.append(char)
            continue
        if char == "'" and not in_double:
            in_single = not in_single
            current_cmd.append(char)
            continue
        if char == '"' and not in_single:
            in_double = not in_double
            current_cmd.append(char)
            continue
        if not in_single and not in_double:
            if char in unsupported_ops:
                raise ValueError(f"Shell operator '{char}' is not supported for security reasons.")
            if char == '|':
                if i + 1 < len(cmd_str) and cmd_str[i+1] == '|':
                    raise ValueError("Shell operator '||' is not supported for security reasons.")
                if i > 0 and cmd_str[i-1] == '|':
                    continue
                commands.append("".join(current_cmd))
                current_cmd = []
                continue
        current_cmd.append(char)
    if in_single or in_double:
        raise ValueError("Syntax error: unclosed quote")
    commands.append("".join(current_cmd))
    parsed_commands = []
    for c in commands:
        if c.strip():
            parsed_commands.append(shlex.split(c.strip(), posix=posix))
    if not parsed_commands:
        raise ValueError("Empty command")
    return parsed_commands

def run_command(cmd: str) -> str:
    try:
        try:
            cmds = _parse_pipeline(cmd)
        except ValueError as e:
            return f"Error parsing command: {e}"

        processes = []
        with tempfile.TemporaryFile(mode="w+", encoding="utf-8") as temp_err:
            for i, c in enumerate(cmds):
                stdin = processes[-1].stdout if processes else None
                stdout = subprocess.PIPE

                try:
                    p = subprocess.Popen(
                        c,
                        stdin=stdin,
                        stdout=stdout,
                        stderr=temp_err,
                        text=True
                    )
                except FileNotFoundError:
                    for proc in processes:
                        proc.kill()
                        proc.wait()
                    return f"Error: Command not found: {c[0]}"
                except Exception as e:
                    for proc in processes:
                        proc.kill()
                        proc.wait()
                    return f"Error executing {c[0]}: {e}"

                processes.append(p)
                if stdin:
                    stdin.close()

            last_p = processes[-1]
            try:
                stdout_data, _ = last_p.communicate(timeout=30)
            except subprocess.TimeoutExpired:
                for p in processes:
                    p.kill()
                    p.wait()
                return "Command timed out (30s limit)"

            for p in processes[:-1]:
                p.wait()

            temp_err.seek(0)
            stderr_data = temp_err.read()

            output = (stdout_data or "") + (stderr_data or "")
            return output.strip() or "(no output)"
    except Exception as e:
        return f"Error: {e}"

print("Test 1: Normal pipeline")
print(repr(run_command("echo hello | grep h")))
print("Test 2: Intermediate stderr")
print(repr(run_command("ls non_existent_file | grep h")))
print("Test 3: Missing command mid-pipeline")
print(repr(run_command("echo hello | missing_command | grep h")))

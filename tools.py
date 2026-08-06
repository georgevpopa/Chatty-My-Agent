import subprocess
import socket
import urllib.request
from pathlib import Path
import shlex
import os


def read_file(path: str) -> str:
    try:
        return Path(path).read_text(encoding="utf-8")
    except Exception as e:
        return f"Error reading file: {e}"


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
    import tempfile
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


def web_search(query: str) -> str:
    try:
        from duckduckgo_search import DDGS
        with DDGS() as ddgs:
            results = list(ddgs.text(query, max_results=5))
        if not results:
            return "No results found."
        output = ""
        for r in results:
            output += f"**{r['title']}**\n{r['href']}\n{r['body']}\n\n"
        return output.strip()
    except Exception as e:
        return f"Search error: {e}"


def fetch_url(url: str) -> str:
    """Fetch a URL and return its text content."""
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Chatty-Agent/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return resp.read().decode("utf-8", errors="replace")[:5000]
    except Exception as e:
        return f"Error fetching URL: {e}"


def scan_project(path: str) -> str:
    p = Path(path)
    if not p.is_dir():
        return f"Error: {path} is not a directory"
    ignore = {".git", "__pycache__", "node_modules", ".venv", "venv", ".env", "dist", "build"}
    lines = []
    file_count = 0
    for item in sorted(p.rglob("*")):
        if any(part in ignore for part in item.parts):
            continue
        if item.is_file():
            rel = item.relative_to(p)
            size = item.stat().st_size
            lines.append(f"  {rel} ({size} bytes)")
            file_count += 1
            if file_count > 50:
                lines.append("  ... (truncated, too many files)")
                break
    return f"Project: {path}\nFiles ({file_count}):\n" + "\n".join(lines)


def clipboard_copy(text: str) -> bool:
    try:
        subprocess.run("clip", input=text.encode("utf-8"), check=True)
        return True
    except Exception:
        return False


def clipboard_paste() -> str:
    try:
        result = subprocess.run(
            ["powershell", "-command", "Get-Clipboard"],
            capture_output=True, text=True, timeout=5
        )
        return result.stdout.strip()
    except Exception as e:
        return f"Error: {e}"


def check_port(port: int) -> str:
    """Check what's running on a port."""
    try:
        output = run_command(f"netstat -ano | findstr :{port}")
        # run_command returns the output or an error message.
        if output and not output.startswith("Error:") and not output.startswith("(no output)"):
            return f"Port {port} is in use:\n{output}"
        return f"Port {port} is free."
    except Exception as e:
        return f"Error: {e}"


def docker_status() -> str:
    """Get docker container status."""
    try:
        cmd = ["docker", "ps", "--format", "{{.Names}}\t{{.Status}}\t{{.Ports}}"]
        result = subprocess.run(
            cmd,
            shell=False, capture_output=True, text=True, timeout=10
        )
        if result.returncode != 0:
            return f"Docker error: {result.stderr.strip()}"
        return result.stdout.strip() or "No running containers."
    except Exception as e:
        return f"Error: {e}"


def docker_logs(container: str, lines: int = 50) -> str:
    """Get docker container logs."""
    try:
        cmd = ["docker", "logs", "--tail", str(lines), container]
        result = subprocess.run(
            cmd,
            shell=False, capture_output=True, text=True, timeout=10
        )
        return (result.stdout + result.stderr).strip() or "(no logs)"
    except Exception as e:
        return f"Error: {e}"

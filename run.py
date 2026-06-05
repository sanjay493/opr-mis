#!/usr/bin/env python3
import sys
import os
import argparse
import subprocess
import time
import signal

def main():
    parser = argparse.ArgumentParser(description="OPR-MIS Single Terminal Runner (Cross-Platform)")
    parser.add_argument("--fe-port", type=int, default=3001, help="Frontend port (default: 3001)")
    parser.add_argument("--be-port", type=int, default=8001, help="Backend port (default: 8001)")
    parser.add_argument("--mode", choices=["dev", "prod"], default="dev", help="Execution mode (dev/prod, default: dev)")
    parser.add_argument("--turbo", action="store_true", help="Start frontend dev server with Turbopack instead of Webpack")
    parser.add_argument("--max-old-space-size", type=int, default=2048, help="Node.js max-old-space-size in MB (default: 2048)")
    args = parser.parse_args()

    # Determine system and paths
    is_windows = os.name == "nt"
    root_dir = os.path.dirname(os.path.abspath(__file__))
    
    be_dir = os.path.join(root_dir, "backend")
    fe_dir = os.path.join(root_dir, "frontend")

    # 1. Setup Backend Python Virtual Environment
    if is_windows:
        python_exe = os.path.join(be_dir, "venv", "Scripts", "python.exe")
        uvicorn_cmd = os.path.join(be_dir, "venv", "Scripts", "uvicorn.exe")
    else:
        python_exe = os.path.join(be_dir, "venv", "bin", "python")
        uvicorn_cmd = os.path.join(be_dir, "venv", "bin", "uvicorn")

    if not os.path.exists(python_exe):
        print(f"[*] Warning: Virtualenv python not found at {python_exe}.")
        print("[*] Falling back to default system 'python3'/'python' and 'uvicorn' command.")
        python_exe = "python3" if not is_windows else "python"
        uvicorn_cmd = "uvicorn"

    # 2. Production Build Check
    if args.mode == "prod":
        print("[*] Production mode selected. Building Next.js frontend assets...")
        build_env = os.environ.copy()
        build_env["BACKEND_URL"] = f"http://127.0.0.1:{args.be_port}"
        # Run NextJS production build
        try:
            subprocess.run("npm run build", shell=True, cwd=fe_dir, env=build_env, check=True)
            print("[*] Frontend production assets built successfully.")
        except subprocess.CalledProcessError as e:
            print(f"Error during frontend build: {e}")
            sys.exit(1)

    # 3. Launch Backend
    print(f"[*] Starting Backend on port {args.be_port} ({args.mode} mode)...")
    be_args = [
        uvicorn_cmd if os.path.exists(uvicorn_cmd) else "uvicorn",
        "app.main:app",
        "--host", "0.0.0.0" if args.mode == "prod" else "127.0.0.1",
        "--port", str(args.be_port)
    ]
    if args.mode == "dev":
        be_args.append("--reload")

    be_proc = None
    fe_proc = None

    try:
        # Start backend
        be_proc = subprocess.Popen(be_args, cwd=be_dir)

        # 4. Launch Frontend
        print(f"[*] Starting Frontend on port {args.fe_port} ({args.mode} mode)...")
        fe_env = os.environ.copy()
        fe_env["BACKEND_URL"] = f"http://127.0.0.1:{args.be_port}"
        # Increase Node.js memory limit to prevent out-of-memory errors during compilation
        fe_env["NODE_OPTIONS"] = f"--max-old-space-size={args.max_old_space_size}"
        
        if args.mode == "dev":
            if args.turbo:
                fe_cmd = f"npm run dev -- --turbo -p {args.fe_port}"
            else:
                fe_cmd = f"npm run dev -- --webpack -p {args.fe_port}"
        else:
            fe_cmd = f"npm run start -- -p {args.fe_port}"

        # Use process groups on Unix to prevent orphaned child processes
        if not is_windows:
            fe_proc = subprocess.Popen(fe_cmd, shell=True, cwd=fe_dir, env=fe_env, preexec_fn=os.setsid)
        else:
            fe_proc = subprocess.Popen(fe_cmd, shell=True, cwd=fe_dir, env=fe_env)

        print(f"\n==================================================================")
        print(f"OPR-MIS Application is active and running!")
        print(f"  -> Frontend:   http://localhost:{args.fe_port}")
        print(f"  -> Backend API: http://localhost:{args.be_port}")
        print(f"  -> Environment: {args.mode.upper()}")
        print(f"Press Ctrl+C in this terminal to gracefully stop both servers.")
        print(f"==================================================================\n")

        # Monitor processes loop
        while True:
            be_status = be_proc.poll()
            fe_status = fe_proc.poll()

            if be_status is not None:
                print(f"[*] Backend server stopped (exit code: {be_status}).")
                break
            if fe_status is not None:
                print(f"[*] Frontend server stopped (exit code: {fe_status}).")
                break

            time.sleep(1)

    except KeyboardInterrupt:
        print("\n[*] Ctrl+C received. Shutting down application servers...")
    finally:
        # Graceful cleanup of processes
        if be_proc and be_proc.poll() is None:
            print("[*] Stopping Backend server...")
            if is_windows:
                subprocess.run(f"taskkill /F /T /PID {be_proc.pid}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                be_proc.terminate()
                try:
                    be_proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    be_proc.kill()

        if fe_proc and fe_proc.poll() is None:
            print("[*] Stopping Frontend server...")
            if not is_windows:
                try:
                    # Kill whole process group on Unix
                    os.killpg(os.getpgid(fe_proc.pid), signal.SIGTERM)
                except Exception:
                    fe_proc.terminate()
            else:
                subprocess.run(f"taskkill /F /T /PID {fe_proc.pid}", shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            try:
                fe_proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                if not is_windows:
                    try:
                        os.killpg(os.getpgid(fe_proc.pid), signal.SIGKILL)
                    except Exception:
                        pass
                else:
                    fe_proc.kill()

        print("[*] Clean shutdown completed. Goodbye!")

if __name__ == "__main__":
    main()

import asyncio
import tempfile
import shutil
import os
import resource
import time
from app.models.execution import ExecutionResult, ExecutionStatus

def set_limits():
    # 128 MB in bytes for virtual memory
    mem_limit = 128 * 1024 * 1024
    # 2 seconds CPU time
    cpu_limit = 2
    
    # Set memory limit
    resource.setrlimit(resource.RLIMIT_AS, (mem_limit, mem_limit))
    # Set CPU time limit
    resource.setrlimit(resource.RLIMIT_CPU, (cpu_limit, cpu_limit))

class CExecutionService:
    async def compile_and_run(self, c_code: str, stdin: str = "") -> ExecutionResult:
        temp_dir = tempfile.mkdtemp(prefix="cexec_")
        source_path = os.path.join(temp_dir, "source.c")
        binary_path = os.path.join(temp_dir, "output")
        start_time = time.perf_counter()

        try:
            # 1. Write source file
            with open(source_path, "w") as f:
                f.write(c_code)

            # 2. Compile with gcc
            compile_process = await asyncio.create_subprocess_exec(
                "gcc", "-O2", "-Wall", source_path, "-o", binary_path,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            c_stdout, c_stderr = await compile_process.communicate()

            # 3. Check compilation success
            if compile_process.returncode != 0:
                return ExecutionResult(
                    success=False,
                    stdout=c_stdout.decode("utf-8", errors="replace"),
                    stderr=c_stderr.decode("utf-8", errors="replace"),
                    exit_code=compile_process.returncode,
                    execution_time_ms=(time.perf_counter() - start_time) * 1000,
                    status=ExecutionStatus.COMPILE_ERROR
                )

            # 4. Run binary with resource limits
            run_process = await asyncio.create_subprocess_exec(
                binary_path,
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                preexec_fn=set_limits
            )

            try:
                # Wait for execution with 2.0s wall-clock timeout
                r_stdout, r_stderr = await asyncio.wait_for(run_process.communicate(input=stdin.encode('utf-8')), timeout=2.0)
                
                status = ExecutionStatus.SUCCESS
                if run_process.returncode != 0:
                    status = ExecutionStatus.RUNTIME_ERROR
                    # Checking if exit code corresponds to SIGSEGV (139) which might be caused by memory limits
                    if run_process.returncode == -9 or run_process.returncode == 137:
                        status = ExecutionStatus.MEMORY_LIMIT_EXCEEDED
                        
                return ExecutionResult(
                    success=run_process.returncode == 0,
                    stdout=r_stdout.decode("utf-8", errors="replace"),
                    stderr=r_stderr.decode("utf-8", errors="replace"),
                    exit_code=run_process.returncode,
                    execution_time_ms=(time.perf_counter() - start_time) * 1000,
                    status=status
                )

            except asyncio.TimeoutError:
                # 5. Handle timeout gracefully
                try:
                    run_process.terminate()
                    await asyncio.wait_for(run_process.wait(), timeout=0.1)
                except (asyncio.TimeoutError, ProcessLookupError):
                    try:
                        run_process.kill()
                    except ProcessLookupError:
                        pass
                
                return ExecutionResult(
                    success=False,
                    stdout="",
                    stderr="Execution timed out.",
                    exit_code=-1,
                    execution_time_ms=(time.perf_counter() - start_time) * 1000,
                    status=ExecutionStatus.TIMEOUT
                )

        finally:
            # 6. Cleanup
            shutil.rmtree(temp_dir, ignore_errors=True)

# Create a singleton instance for ease of use
c_executor = CExecutionService()

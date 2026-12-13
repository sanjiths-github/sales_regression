"""Execute with this interpreter, without installing/registering another environment."""
from pathlib import Path
import sys
import nbformat
from nbclient import NotebookClient
from jupyter_client import KernelManager
from jupyter_client.kernelspec import KernelSpec

ROOT = Path(__file__).resolve().parents[1]
class EnvironmentKernelManager(KernelManager):
    @property
    def kernel_spec(self):
        return KernelSpec(argv=[sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}'], display_name='Project .venv', language='python')

path = ROOT / 'notebooks/sales_regression.ipynb'
nb = nbformat.read(path, as_version=4)
client = NotebookClient(nb, timeout=300, resources={'metadata': {'path': str(ROOT)}}, kernel_manager_class=EnvironmentKernelManager)
try:
    client.execute()
finally:
    nbformat.write(nb,path)
errors = [o for c in nb.cells if c.cell_type == 'code' for o in c.outputs if o.output_type == 'error']
assert not errors, errors
assert all(c.execution_count is not None for c in nb.cells if c.cell_type == 'code')
print('Notebook executed and saved; no cell errors.')
